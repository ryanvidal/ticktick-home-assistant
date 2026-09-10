# Home Assistant TickTick Integration

![Static Badge](https://img.shields.io/badge/made%20with-fun-green?style=for-the-badge)
![GitHub Repo stars](https://img.shields.io/github/stars/Hantick/ticktick-home-assistant?style=for-the-badge&color=%23AFB0CC)
![GitHub Release](https://img.shields.io/github/v/release/Hantick/ticktick-home-assistant?style=for-the-badge&color=%231CB00A)

This integration implements the [TickTick Open API](https://developer.ticktick.com/docs#/openapi) with support for [To-do list](https://www.home-assistant.io/integrations/todo/) entities and exposes extensive actions/services in Home Assistant, allowing you to manage your tasks, projects, tags, and habits programmatically 😎

---

## Installation & Authentication

This integration supports two authentication methods:

### Option 1: Personal API Token (Recommended & Easiest)
1. Log in to the [TickTick Web App](https://ticktick.com/webapp/).
2. Click your avatar in the top-left corner, then go to **Settings** > **Account** > **API Token**.
3. Generate and copy your API Token.
4. In Home Assistant, go to **Settings** → **Devices & services** → **Add Integration** → Search for **TickTick**.
5. Select **Personal API Token**, paste your token, and submit.

### Option 2: OAuth2 Application Credentials
1. Navigate to the [TickTick Developer Center](https://developer.ticktick.com/manage) and click `New App`.
2. Name your app and set the `OAuth redirect URL` to `https://my.home-assistant.io/redirect/oauth` (or your local URL, e.g. `http://homeassistant.local:8123`).
3. In Home Assistant under **Settings** → **Devices & services**, use the 3 dots menu to open **Application credentials** (`/config/application_credentials`). Enter your TickTick Client ID and Secret.
4. Add the TickTick integration and select **OAuth2 Application Credentials**.

---

## Features

- **To-do List Entities**: Each active TickTick list appears as a To-do list entity in Home Assistant.
- **Bi-directional Task Completion**: Mark tasks complete or reopen/uncomplete tasks directly from the Home Assistant To-do card.
- **Due Dates & Descriptions**: Full synchronization for due dates, descriptions/notes, and subtasks.

---

## Exposed Actions & Services

### Task Services
- `ticktick.get_task`: Retrieve task details by `projectId` and `taskId`.
- `ticktick.create_task`: Create a task with support for title, content, description, due date, start date, timezone, priority, tags, subtasks, recurrence (`repeatFlag`, `repeatFrom`), reminders, and parent task ID.
- `ticktick.update_task`: Update any field on an existing task, including status (reopen/complete/abandon), tags, priority, etc.
- `ticktick.complete_task`: Mark a single task as complete.
- `ticktick.complete_multiple_tasks`: Batch complete up to 50 tasks in one call.
- `ticktick.delete_task`: Delete a task.
- `ticktick.move_task`: Move a task between projects/lists.
- `ticktick.search_tasks`: Search tasks by keyword with optional filters for project IDs, tags, status, and due date range.

### Project Services
- `ticktick.get_projects`: Retrieve basic information for all active projects.
- `ticktick.get_project`: Retrieve details for a single project by `projectId`.
- `ticktick.get_detailed_project`: Retrieve a project along with its tasks and Kanban columns.
- `ticktick.create_project`: Create a new project (list) with name, color, sortOrder, viewMode (list/kanban/timeline), and kind (TASK/NOTE).
- `ticktick.update_project`: Update name, color, sortOrder, or viewMode of an existing project.
- `ticktick.delete_project`: Delete a project by `projectId`.

### Tag Services
- `ticktick.get_tags`: List all account tags.
- `ticktick.create_tag`: Create a new tag with name, label, and color.

### Habit Services
- `ticktick.get_habits`: List all habits and goals.
- `ticktick.checkin_habit`: Record a check-in for a habit (ideal for automations when completing daily routines or sensor-triggered milestones).
