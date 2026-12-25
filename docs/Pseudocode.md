# Pseudocode – DSA Case Study 27: Undo and Redo for a Text Editor

## 1. Command-Based Insert
```text
PROCEDURE CommandInsert(doc, undoStack, redoStack, pos, text):
    VALIDATE 0 <= pos <= LENGTH(doc)
    cmd <- NEW InsertCommand(pos, text)
    doc <- doc[0..pos] + text + doc[pos..end]
    PUSH(undoStack, cmd)
    CLEAR(redoStack)
    RETURN doc
```

## 2. Command-Based Delete
```text
PROCEDURE CommandDelete(doc, undoStack, redoStack, pos, len):
    VALIDATE 0 <= pos AND len >= 0 AND pos + len <= LENGTH(doc)
    deleted <- doc[pos .. pos + len]
    cmd <- NEW DeleteCommand(pos, len, deleted)
    doc <- doc[0..pos] + doc[pos + len .. end]
    PUSH(undoStack, cmd)
    CLEAR(redoStack)
    RETURN doc
```

## 3. Command-Based Replace
```text
PROCEDURE CommandReplace(doc, undoStack, redoStack, pos, len, newText):
    VALIDATE 0 <= pos AND len >= 0 AND pos + len <= LENGTH(doc)
    original <- doc[pos .. pos + len]
    cmd <- NEW ReplaceCommand(pos, len, original, newText)
    doc <- doc[0..pos] + newText + doc[pos + len .. end]
    PUSH(undoStack, cmd)
    CLEAR(redoStack)
    RETURN doc
```

## 4. Command-Based Undo & Redo
```text
PROCEDURE CommandUndo(doc, undoStack, redoStack):
    IF IS_EMPTY(undoStack) THEN
        RETURN False
    cmd <- POP(undoStack)
    doc <- cmd.Undo(doc)
    PUSH(redoStack, cmd)
    RETURN True

PROCEDURE CommandRedo(doc, undoStack, redoStack):
    IF IS_EMPTY(redoStack) THEN
        RETURN False
    cmd <- POP(redoStack)
    doc <- cmd.Redo(doc)
    PUSH(undoStack, cmd)
    RETURN True
```

## 5. Compound Operation
```text
PROCEDURE CompoundExecute(doc, undoStack, redoStack, ops):
    executed <- EMPTY_LIST
    FOR each op IN ops:
        TRY
            doc <- op.Execute(doc)
            APPEND(executed, op)
        ON ERROR:
            FOR each doneOp IN REVERSE(executed):
                doc <- doneOp.Undo(doc)
            RAISE ERROR
    PUSH(undoStack, NEW CompoundCommand(executed))
    CLEAR(redoStack)
    RETURN doc

PROCEDURE CompoundUndo(doc, cmdList):
    FOR each cmd IN REVERSE(cmdList):
        doc <- cmd.Undo(doc)
    RETURN doc
```

## 6. Snapshot-Based Edit, Undo & Redo
```text
PROCEDURE SnapshotEdit(doc, undoStack, redoStack, newDoc):
    PUSH(undoStack, doc)
    CLEAR(redoStack)
    RETURN newDoc

PROCEDURE SnapshotUndo(doc, undoStack, redoStack):
    IF IS_EMPTY(undoStack) THEN
        RETURN False
    PUSH(redoStack, doc)
    doc <- POP(undoStack)
    RETURN True

PROCEDURE SnapshotRedo(doc, undoStack, redoStack):
    IF IS_EMPTY(redoStack) THEN
        RETURN False
    PUSH(undoStack, doc)
    doc <- POP(redoStack)
    RETURN True
```
