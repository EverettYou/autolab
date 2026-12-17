/** Lightweight Typst StreamLanguage for the Notes code editor. */
function typstMode() {
  function tokenBase(stream, state) {
    if (stream.match("//")) {
      stream.skipToEnd();
      return "comment";
    }
    if (stream.match("/*")) {
      state.tokenize = tokenComment;
      return tokenComment(stream, state);
    }
    if (stream.match("```")) {
      state.tokenize = tokenFence;
      return "string";
    }
    if (stream.match("$$") || stream.match("$")) {
      state.tokenize = tokenMath;
      return "keyword";
    }
    if (stream.match(/^#[a-zA-Z_][\w.-]*/)) return "keyword";
    if (stream.match(/^@(?:[\w.-]+|"[^"]*")/)) return "atom";
    if (stream.match(/^"(?:[^"\\]|\\.)*"/) || stream.match(/^'(?:[^'\\]|\\.)*'/)) return "string";
    if (stream.match(/^\d+(?:\.\d+)?(?:em|pt|mm|cm|in|%)?/)) return "number";
    if (stream.match(/^(==+|---+|\*+|_+|`+)/)) return "strong";
    if (stream.match(/^[=]+/)) return "heading";
    if (stream.match(/^[\[\](){}]/)) return "bracket";
    if (stream.match(/^[=<>!+\-*/%|&?,.;:]/)) return "operator";
    if (stream.match(/^\\[a-zA-Z]+/)) return "tag";
    stream.next();
    return null;
  }

  function tokenComment(stream, state) {
    while (!stream.eol()) {
      if (stream.match("*/")) {
        state.tokenize = tokenBase;
        break;
      }
      stream.next();
    }
    return "comment";
  }

  function tokenFence(stream, state) {
    while (!stream.eol()) {
      if (stream.match("```")) {
        state.tokenize = tokenBase;
        break;
      }
      stream.next();
    }
    return "string";
  }

  function tokenMath(stream, state) {
    if (stream.eatSpace()) return null;
    if (stream.match("$$") || stream.match("$")) {
      state.tokenize = tokenBase;
      return "keyword";
    }
    if (stream.match(/^\\[a-zA-Z]+/)) return "tag";
    if (stream.match(/^[a-zA-Z]+/)) return "variableName.special";
    if (stream.match(/^[\d.]+/)) return "number";
    stream.next();
    return "atom";
  }

  return {
    name: "typst",
    startState() {
      return { tokenize: tokenBase };
    },
    copyState(state) {
      return { tokenize: state.tokenize };
    },
    token(stream, state) {
      if (stream.eatSpace()) return null;
      return state.tokenize(stream, state);
    },
    languageData: {
      commentTokens: { line: "//", block: { open: "/*", close: "*/" } },
    },
  };
}

const typst = typstMode();
export { typst };
