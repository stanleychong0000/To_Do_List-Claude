# Plan: Add Edit Functionality to Todo App

## Overview
Allow users to edit the title of any existing action item.

---

## Changes Required

### 1. app.py — Add edit route

Add a new route that handles both showing the edit form (GET) and saving the update (POST):

```python
@app.route("/edit/<int:todo_id>", methods=["GET", "POST"])
def edit(todo_id):
    with get_db() as conn:
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            if title:
                conn.execute("UPDATE todos SET title=? WHERE id=?", (title, todo_id))
            return redirect(url_for("index"))
        todo = conn.execute("SELECT * FROM todos WHERE id=?", (todo_id,)).fetchone()
    return render_template("edit.html", todo=todo)
```

### 2. templates/index.html — Add edit button per item

Add a pencil link next to the delete button on each todo item:

```html
<a class="edit-link" href="/edit/{{ todo.id }}" title="Edit">&#9998;</a>
```

### 3. templates/edit.html — New edit page

A simple page with:
- Input pre-filled with the current todo title
- Form POSTs to /edit/{{ todo.id }}
- A Cancel link back to /

---

## Summary

- Files changed: app.py, templates/index.html
- Files created: templates/edit.html
- No new dependencies required
