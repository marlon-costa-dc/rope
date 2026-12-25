"""Source inference agrees with Python's unchanged-value descriptors."""

from textwrap import dedent

import pytest

from rope.base import evaluate, libutils, pyobjects
from rope.base.project import Project
from rope.refactor.rename import Rename

SOURCE = dedent("""\
    def native(value):
        return value
    class Export:
        def __init__(self, value):
            self._value = value
        def __get__(self, instance, owner=None):
            return self._value
    class Owner:
        exported = Export({argument})
    class Derived(Owner):
        pass
    selected = {access}.exported
""")


@pytest.mark.parametrize("access", ["Owner", "Owner()", "Derived", "Derived()"])
@pytest.mark.parametrize("argument", ["native", "value=native"])
def test_native_value_descriptor_preserves_identity(tmp_path, access, argument):
    source = SOURCE.format(access=access, argument=argument)
    namespace = {}
    exec(source, namespace)
    assert namespace["selected"] is namespace["native"]
    project = Project(str(tmp_path), ropefolder=None)
    try:
        scope = libutils.get_string_scope(project, source)
        assert scope["selected"].get_object() is scope["native"].get_object()
    finally:
        project.close()


@pytest.mark.parametrize("access", ["Owner", "Owner()"])
@pytest.mark.parametrize("transformation", ["getter", "initializer"])
def test_transforming_descriptor_does_not_reuse_constructor_identity(
    tmp_path, access, transformation
):
    source = SOURCE.format(access=access, argument="native")
    if transformation == "getter":
        source = source.replace("return self._value", "return lambda value: value")
    else:
        source = source.replace("self._value = value", "self._value = lambda value: value")
    namespace = {}
    exec(source, namespace)
    assert namespace["selected"] is not namespace["native"]
    project = Project(str(tmp_path), ropefolder=None)
    try:
        scope = libutils.get_string_scope(project, source)
        assert scope["selected"].get_object() is not scope["native"].get_object()
    finally:
        project.close()


@pytest.mark.parametrize("access", ["Owner", "Owner()"])
@pytest.mark.parametrize(
    "rebinding",
    [
        "    __get__ = lambda self, instance, owner=None: str\n",
        "    __init__ = lambda self, value: setattr(self, '_value', str)\n",
    ],
)
def test_rebound_descriptor_method_does_not_reuse_constructor_identity(
    tmp_path, access, rebinding
):
    source = SOURCE.format(access=access, argument="native").replace(
        "        return self._value\n",
        "        return self._value\n" + rebinding,
    )
    namespace = {}
    exec(source, namespace)
    assert namespace["selected"] is not namespace["native"]
    project = Project(str(tmp_path), ropefolder=None)
    try:
        scope = libutils.get_string_scope(project, source)
        assert scope["selected"].get_object() is not scope["native"].get_object()
    finally:
        project.close()


def test_attribute_write_index_tracks_recaptured_native_source(tmp_path):
    project = Project(str(tmp_path), ropefolder=None)
    try:
        resource = project.root.create_file("subject.py")
        source = SOURCE.format(access="Owner", argument="native")
        resource.write(source)
        old = project.get_pymodule(resource).get_source_binding_index()
        assert old.attribute_writes("exported") == ()
        updated = source.replace("selected =", "Owner.exported = native\nselected =")
        namespace = {}
        exec(updated, namespace)
        assert namespace["selected"] is namespace["native"]
        resource.write(updated)
        new = project.get_pymodule(resource).get_source_binding_index()
        assert len(new.attribute_writes("exported")) == 1
        assert old.attribute_writes("exported") == ()
    finally:
        project.close()


FUNCTION_ATTRIBUTES = dedent("""\
    class First:
        pass
    class Second:
        pass
    def give(value):
        return value
    def one():
        pass
    def two():
        pass
""")


@pytest.mark.parametrize(
    "writes",
    [
        pytest.param("one.kind = give(First)", id="call"),
        pytest.param(
            "one.kind = First\none.kind = give(one.kind)", id="reads-itself-in-a-call"
        ),
        pytest.param("one.kind = First\none.kind = one.kind", id="reads-itself"),
        pytest.param(
            "kind = First\none.kind = kind\nkind = Second", id="name-bound-again"
        ),
        pytest.param(
            "two.kind = First\none.kind = two.kind\ntwo.kind = Second",
            id="attribute-written-again",
        ),
        pytest.param(
            "one.kind = Second\ntwo.kind = First\none.old = one.kind\n"
            "one.kind = two.kind\ntwo.kind = one.old",
            id="swap",
        ),
        pytest.param(
            "two.kind = First\ndef read():\n    return two.kind\n"
            "one.kind = read()\ntwo.kind = Second",
            id="function-that-reads-an-attribute",
        ),
        pytest.param(
            "kind = Second\none.get = lambda: kind\nkind = First\none.kind = one.get()",
            id="lambda-reads-the-last-binding",
        ),
        pytest.param(
            "kind = Second\none.get = (lambda: kind,)[0]\nkind = First\n"
            "one.kind = one.get()",
            id="stored-lambda-reads-the-last-binding",
        ),
        pytest.param(
            "kind = Second\none.get = lambda other=kind: kind\nkind = First\n"
            "one.kind = one.get()",
            id="lambda-default-and-body",
        ),
    ],
)
def test_function_attribute_write_follows_the_source_order(tmp_path, writes):
    source = f"{FUNCTION_ATTRIBUTES}{writes}\nselected = one.kind\n"
    namespace = {}
    exec(source, namespace)
    assert namespace["selected"] is namespace["First"]
    project = Project(str(tmp_path), ropefolder=None)
    try:
        scope = libutils.get_string_scope(project, source)
        assert scope["selected"].get_object() is scope["First"].get_object()
    finally:
        project.close()


def test_lambda_that_may_run_at_the_write_has_no_certain_value(tmp_path):
    source = (
        f"{FUNCTION_ATTRIBUTES}kind = First\none.kind = (lambda: kind)()\n"
        "kind = Second\nselected = one.kind\n"
    )
    project = Project(str(tmp_path), ropefolder=None)
    try:
        scope = libutils.get_string_scope(project, source)
        assert scope["selected"].get_object() is pyobjects.get_unknown()
    finally:
        project.close()


def test_interrupted_attribute_writes_are_applied_on_the_next_read(
    tmp_path, monkeypatch
):
    source = f"{FUNCTION_ATTRIBUTES}one.old = Second\none.kind = First\n"
    project = Project(str(tmp_path), ropefolder=None)
    try:
        with monkeypatch.context() as interrupted:

            def interrupt(scope, node):
                raise KeyboardInterrupt

            interrupted.setattr(evaluate, "eval_node", interrupt)
            with pytest.raises(KeyboardInterrupt):
                module = libutils.get_string_module(project, source)
                module.get_attributes()
        assert module["one"].get_object()["kind"].get_object() is (
            module["First"].get_object()
        )
    finally:
        project.close()


def test_function_attribute_that_calls_its_module_keeps_the_scopes(tmp_path):
    source = dedent("""\
        def clean(text):
            return text
        def read():
            pass
        read.__doc__ = clean(read.__doc__)
    """)
    project = Project(str(tmp_path), ropefolder=None)
    try:
        scope = libutils.get_string_scope(project, source)
        assert [inner.pyobject.get_name() for inner in scope.get_scopes()] == [
            "clean",
            "read",
        ]
    finally:
        project.close()


def test_rename_in_a_module_whose_attribute_reads_itself(tmp_path):
    project = Project(str(tmp_path), ropefolder=None)
    try:
        module = project.root.create_file("subject.py")
        module.write("def target():\n    pass\ntarget.x = 1\ntarget.x = target.x\n")
        project.do(Rename(project, module, 4).get_changes("renamed"))
        assert module.read() == (
            "def renamed():\n    pass\nrenamed.x = 1\nrenamed.x = renamed.x\n"
        )
    finally:
        project.close()
