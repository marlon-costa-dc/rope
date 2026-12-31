import copy
import io
import tokenize
from abc import ABC, abstractmethod
from typing import List, Optional, Protocol, Tuple


class ImportStatement:
    """Represent an import in a module

    `readonly` attribute controls whether this import can be changed
    by import actions or not.

    """

    def __init__(
        self, import_info, start_line, end_line, main_statement=None, blank_lines=0
    ):
        self.start_line = start_line
        self.end_line = end_line
        self.readonly = False
        self.main_statement = main_statement
        self._import_info = None
        self.import_info = import_info
        self._main_names = import_info.names_and_aliases
        self._is_changed = False
        self.new_start = None
        self.blank_lines = blank_lines
        self.leading_comments = []
        # Set when other statements share the logical line of this one
        self.shared_line = None

    def _get_import_info(self):
        return self._import_info

    def _set_import_info(self, new_import):
        if (
            not self.readonly
            and new_import is not None
            and not new_import == self._import_info
        ):
            self._is_changed = True
            self._import_info = new_import

    import_info = property(_get_import_info, _set_import_info)

    def get_import_statement(self):
        if self.main_statement is None:
            return self.import_info.get_import_statement()
        if self._is_changed:
            return self._get_changed_statement()
        return self.main_statement

    def _get_changed_statement(self):
        """Write the new names and keep the comments of the old statement

        A comment on the line of a name, or alone above it, belongs to that
        name and leaves with it. Any other comment belongs to the statement.
        """
        statement = self.import_info.get_import_statement()
        if self.import_info.is_empty() or "#" not in self.main_statement:
            return statement
        comments = _ImportComments(self.main_statement, self._main_names)
        names = self.import_info.names_and_aliases
        head, separator, _ = statement.partition(" import ")
        if not separator or ("*", None) in names:
            kept = [comments.start, *comments.last, comments.end]
            return "  ".join([statement, *filter(None, kept)])
        body = []
        for pair in names:
            above, beside = comments.pop_name(pair, names)
            body.extend(f"    {comment}" for comment in above)
            name, alias = pair
            line = f"    {name} as {alias}," if alias else f"    {name},"
            body.append("  ".join([line, *beside]))
        body.extend(f"    {comment}" for comment in comments.last)
        end = f"  {comments.end}" if comments.end else ""
        if not comments.start and not any("#" in line for line in body):
            return statement + end
        start = f"  {comments.start}" if comments.start else ""
        return "\n".join([f"{head} import ({start}", *body, f"){end}"])

    def empty_import(self):
        self.import_info = ImportInfo.get_empty_import()

    def move(self, lineno, blank_lines=0):
        self.new_start = lineno
        self.blank_lines = blank_lines

    def get_old_location(self):
        return self.start_line, self.end_line

    def get_new_start(self):
        return self.new_start

    def is_changed(self):
        """Whether the names differ from the ones in the source"""
        return self._is_changed

    def accept(self, visitor):
        return visitor.dispatch(self)


class _ImportComments:
    """The comments of an import statement by the part they belong to

    `start` follows the opening parenthesis, `last` holds the comments alone
    after every name, and `end` follows the statement. The others go with a name.
    """

    def __init__(self, statement, names):
        self.start = ""
        self.end = ""
        self.last = []
        self._above = {}
        self._lines = []
        line_names = []
        above = []
        position = 0
        first_row = 0
        previous = ""
        inside = False
        in_name = False
        for token in tokenize.generate_tokens(io.StringIO(statement).readline):
            if token.type == tokenize.COMMENT:
                if not inside and (token.start[0] == first_row or not line_names):
                    self.end = token.string
                elif token.line.lstrip().startswith("#"):
                    above.append(token.string)
                elif line_names or position:
                    named = line_names or [names[position - 1]]
                    self._lines.append((token.string, named))
                else:
                    self.start = token.string
            elif token.type in (tokenize.NL, tokenize.NEWLINE):
                line_names = []
            elif token.string == "(" and previous == "import":
                inside = True
                first_row = token.start[0]
            elif token.string in (",", ")") and inside:
                position += in_name
                in_name = False
                inside = token.string != ")"
            elif inside and token.type == tokenize.NAME:
                pair = names[position]
                if not in_name and above:
                    self._above.setdefault(pair, []).extend(above)
                    above = []
                in_name = True
                if pair not in line_names:
                    line_names.append(pair)
            previous = token.string
        self.last = above

    def pop_name(self, pair, names):
        """Take the comments above `pair` and the ones beside it

        The comment of a line goes to the last of its names still in `names`.
        """
        beside = []
        others = []
        for comment, line_names in self._lines:
            remaining = [name for name in line_names if name in names]
            if remaining and remaining[-1] == pair:
                beside.append(comment)
            else:
                others.append((comment, line_names))
        self._lines = others
        return self._above.pop(pair, []), beside


class ImportInfo(ABC):
    names_and_aliases: List[Tuple[str, Optional[str]]]
    is_lazy: bool = False

    @abstractmethod
    def get_imported_primaries(self, context) -> List[str]: ...

    def get_imported_names(self, context):
        return [
            primary.split(".")[0] for primary in self.get_imported_primaries(context)
        ]

    def __repr__(self):
        return f'<{self.__class__.__name__} "{self.get_import_statement()}">'

    def _with_names(self, names_and_aliases):
        """Rebuild an import with a different set of names, keeping its other properties."""
        result = copy.copy(self)
        result.names_and_aliases = names_and_aliases
        return result

    @abstractmethod
    def get_import_statement(self) -> str: ...

    def is_empty(self):
        pass

    def __hash__(self):
        return hash(self.get_import_statement())

    def _are_name_and_alias_lists_equal(self, list1, list2):
        if len(list1) != len(list2):
            return False
        for pair1, pair2 in zip(list1, list2):
            if pair1 != pair2:
                return False
        return True

    def __eq__(self, obj):
        return (
            isinstance(obj, self.__class__)
            and self.get_import_statement() == obj.get_import_statement()
        )

    def __ne__(self, obj):
        return not self.__eq__(obj)

    @staticmethod
    def get_empty_import():
        return EmptyImport()


class NormalImport(ImportInfo):
    def __init__(
        self,
        names_and_aliases: List[Tuple[str, Optional[str]]],
        *,
        is_lazy: bool = False,
    ) -> None:
        self.names_and_aliases = names_and_aliases
        self.is_lazy = is_lazy

    def get_imported_primaries(self, context) -> List[str]:
        result = []
        for name, alias in self.names_and_aliases:
            if alias:
                result.append(alias)
            else:
                result.append(name)
        return result

    def get_import_statement(self) -> str:
        result = "lazy import " if self.is_lazy else "import "
        for name, alias in self.names_and_aliases:
            result += name
            if alias:
                result += " as " + alias
            result += ", "
        return result[:-2]

    def is_empty(self):
        return len(self.names_and_aliases) == 0


class FromImport(ImportInfo):
    module_name: str
    level: int

    def __init__(
        self,
        module_name: str,
        level: int,
        names_and_aliases: List[Tuple[str, Optional[str]]],
        *,
        is_lazy: bool = False,
    ):
        self.module_name = module_name
        self.level = level
        self.names_and_aliases = names_and_aliases
        self.is_lazy = is_lazy

    def get_imported_primaries(self, context) -> List[str]:
        if self.names_and_aliases[0][0] == "*":
            module = self.get_imported_module(context)
            return [name for name in module if not name.startswith("_")]
        result = []
        for name, alias in self.names_and_aliases:
            if alias:
                result.append(alias)
            else:
                result.append(name)
        return result

    def get_imported_resource(self, context):
        """Get the imported resource

        Returns `None` if module was not found.
        """
        if self.level == 0:
            return context.project.find_module(self.module_name, folder=context.folder)
        else:
            return context.project.find_relative_module(
                self.module_name, context.folder, self.level
            )

    def get_imported_module(self, context):
        """Get the imported `PyModule`

        Raises `rope.base.exceptions.ModuleNotFoundError` if module
        could not be found.
        """
        if self.level == 0:
            return context.project.get_module(self.module_name, context.folder)
        else:
            return context.project.get_relative_module(
                self.module_name, context.folder, self.level
            )

    def get_import_statement(self) -> str:
        prefix = "lazy from " if self.is_lazy else "from "
        result = prefix + "." * self.level + self.module_name + " import "
        for name, alias in self.names_and_aliases:
            result += name
            if alias:
                result += " as " + alias
            result += ", "
        return result[:-2]

    def is_empty(self):
        return len(self.names_and_aliases) == 0

    def is_star_import(self):
        return len(self.names_and_aliases) > 0 and self.names_and_aliases[0][0] == "*"


class EmptyImport(ImportInfo):
    names_and_aliases = []

    def is_empty(self):
        return True

    def get_imported_primaries(self, context) -> List[str]:
        return []

    def get_import_statement(self) -> str:
        raise NotImplementedError()


class ImportContext:
    def __init__(self, project, folder):
        self.project = project
        self.folder = folder
