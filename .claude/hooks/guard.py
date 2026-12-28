#!/usr/bin/env python3
"""Block shell commands that could wipe the code base or rewrite shared history.

Claude Code runs this before every Bash call. Exit 2 blocks the call.
It catches the usual forms, not every possible one: a script can still delete
files. The real backstop is GitHub, where main is protected.
"""
import json
import re
import shlex
import sys

SEPARATORS = {"&&", "||", ";", "|", "|&", "&", "(", ")", "{", "}", "!", "then", "do", "else"}
WRAPPERS = {"sudo", "env", "command", "time", "nohup", "xargs", "exec", "nice"}
SHELLS = {"bash", "sh", "zsh", "dash", "eval"}


def split(command):
    """Yield each simple command as a list of words."""
    for line in command.replace("\\\n", " ").splitlines():
        lexer = shlex.shlex(line, posix=True, punctuation_chars=True)
        lexer.whitespace_split = True
        words = []
        for token in lexer:
            if token in SEPARATORS or re.fullmatch(r"[;&|()]+", token):
                if words:
                    yield words
                words = []
            else:
                words.append(token)
        if words:
            yield words


def has_flag(args, short, *long):
    return any(
        a in long or (short and re.fullmatch(r"-[A-Za-z]*[%s][A-Za-z]*" % short, a))
        for a in args
    )


def check_git(args):
    while args and args[0].startswith("-"):  # git -C dir, git -c key=value
        args = args[2:] if args[0] in {"-C", "-c"} else args[1:]
    if not args:
        return None
    sub, rest = args[0], args[1:]
    if sub == "clean" and not has_flag(rest, "n", "--dry-run"):
        return "git clean deletes untracked files"
    if sub == "rm" and has_flag(rest, "r"):
        return "recursive git rm"
    if sub == "push":
        if has_flag(rest, "f", "--force", "--mirror") or any(
            a.startswith(("--force-with-lease", "+")) for a in rest
        ):
            return "force push"
        if has_flag(rest, "d", "--delete") or any(a.startswith(":") for a in rest):
            return "deleting a remote branch"
    return None


def check_words(words):
    while words:
        name = words[0].rsplit("/", 1)[-1]
        if re.match(r"\w+=", words[0]):
            words = words[1:]
        elif name in WRAPPERS:
            words = words[1:]
            while words and words[0].startswith("-"):
                words = words[1:]
        else:
            break
    if not words:
        return None
    name, args = words[0].rsplit("/", 1)[-1], words[1:]
    if name in SHELLS:
        for arg in args:
            if " " in arg and (reason := check(arg)):
                return reason
    if name == "rm":
        if has_flag(args, "rR", "--recursive"):
            return "recursive delete"
        if any(a in {"*", "./*", ".", "/"} for a in args):
            return "deleting everything in a folder"
    if name == "find":
        if "-delete" in args or re.search(r"-(exec|execdir|ok) (\S*/)?rm\b", " ".join(args)):
            return "find with delete"
    if name == "git":
        return check_git(args)
    if name == "gh" and args[:2] == ["repo", "delete"]:
        return "deleting the GitHub repo"
    if name in {"terraform", "tofu"} and ("destroy" in args or "-destroy" in args):
        return "destroying infrastructure"
    if re.match(r"(python|node|perl|ruby)", name) and re.search(r"rmtree|rmSync|rm_rf", " ".join(args)):
        return "recursive delete from an inline script"
    return None


def check(command):
    """Return why the command is blocked, or None if it is fine."""
    try:
        commands = list(split(command))
    except ValueError:  # heredocs and odd quoting: fall back to a text match
        if re.search(r"\brm\s+-\w*[rR]|\bgit\s+clean\b|\bpush\b.*\s(-f|--force)", command):
            return "possible destructive command"
        return None
    for words in commands:
        if reason := check_words(words):
            return reason
    return None


def main():
    try:
        command = json.load(sys.stdin)["tool_input"]["command"]
        reason = check(command)
    except Exception as error:  # fail closed
        reason = f"guard could not read the command ({error})"
    if reason:
        print(
            f"Blocked: {reason}. If this is really needed, stop, explain why to Stephen, "
            "and let him run it. Do not work around this block.",
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
