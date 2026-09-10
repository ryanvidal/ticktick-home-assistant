"""Constants for the TickTick Integration integration."""

DOMAIN = "ticktick"

CONF_ACCESS_TOKEN = "access_token"
CONF_AUTH_TYPE = "auth_type"
AUTH_TYPE_OAUTH2 = "oauth2"
AUTH_TYPE_TOKEN = "token"

OAUTH2_AUTHORIZE = "https://ticktick.com/oauth/authorize"
OAUTH2_TOKEN = "https://ticktick.com/oauth/token"
TICKTICK_HOST = "api.ticktick.com"
API = "open/v1"
BASE_API_URL = f"{TICKTICK_HOST}/{API}"

# === Parameters === #
PROJECT_ID = "projectId"
TASK_ID = "taskId"
PROJECT_GROUP_ID = "projectGroupId"
COLUMN_ID = "columnId"
HABIT_ID = "habitId"
COMMENT_ID = "commentId"
FOCUS_ID = "focusId"

# === Endpoints === #

# === Task Scope ===
GET_TASK = f"{BASE_API_URL}/project/{{{PROJECT_ID}}}/task/{{{TASK_ID}}}"
CREATE_TASK = f"{BASE_API_URL}/task"
UPDATE_TASK = f"{BASE_API_URL}/task/{{{TASK_ID}}}"
COMPLETE_TASK = f"{BASE_API_URL}/project/{{{PROJECT_ID}}}/task/{{{TASK_ID}}}/complete"
COMPLETE_MULTIPLE_TASKS = f"{BASE_API_URL}/task/completeTasks"
DELETE_TASK = GET_TASK
MOVE_TASK = f"{BASE_API_URL}/task/move"
BATCH_TASKS = f"{BASE_API_URL}/task/batch"
GET_COMPLETED_TASKS = f"{BASE_API_URL}/task/completed"
FILTER_TASKS = f"{BASE_API_URL}/task/filter"
GET_UNDONE_TASKS = f"{BASE_API_URL}/task/undone"
SEARCH_TASKS = f"{BASE_API_URL}/task/search"

# === Task Comments ===
TASK_COMMENTS = f"{BASE_API_URL}/project/{{{PROJECT_ID}}}/task/{{{TASK_ID}}}/comments"
ADD_TASK_COMMENT = f"{BASE_API_URL}/project/{{{PROJECT_ID}}}/task/{{{TASK_ID}}}/comment"
DELETE_TASK_COMMENT = f"{BASE_API_URL}/project/{{{PROJECT_ID}}}/task/{{{TASK_ID}}}/comment/{{{COMMENT_ID}}}"

# === Project Scope ===
GET_PROJECTS = f"{BASE_API_URL}/project"
GET_PROJECT = f"{BASE_API_URL}/project/{{{PROJECT_ID}}}"
GET_PROJECTS_WITH_TASKS = f"{BASE_API_URL}/project/{{{PROJECT_ID}}}/data"
GET_PROJECT_MEMBERS = f"{BASE_API_URL}/project/{{{PROJECT_ID}}}/members"
CREATE_PROJECT = f"{BASE_API_URL}/project"
UPDATE_PROJECT = f"{BASE_API_URL}/project/{{{PROJECT_ID}}}"
DELETE_PROJECT = f"{BASE_API_URL}/project/{{{PROJECT_ID}}}"

# === Project Group Scope ===
PROJECT_GROUPS = f"{BASE_API_URL}/project/group"
PROJECT_GROUP = f"{BASE_API_URL}/project/group/{{{PROJECT_GROUP_ID}}}"

# === Column Scope ===
GET_COLUMNS = f"{BASE_API_URL}/project/{{{PROJECT_ID}}}/column"
CREATE_COLUMN = f"{BASE_API_URL}/project/{{{PROJECT_ID}}}/column"
UPDATE_COLUMN = f"{BASE_API_URL}/project/{{{PROJECT_ID}}}/column/{{{COLUMN_ID}}}"
DELETE_COLUMN = f"{BASE_API_URL}/project/{{{PROJECT_ID}}}/column/{{{COLUMN_ID}}}"

# === Tag Scope ===
TAGS = f"{BASE_API_URL}/tag"

# === Habit Scope ===
HABITS = f"{BASE_API_URL}/habit"
HABIT = f"{BASE_API_URL}/habit/{{{HABIT_ID}}}"
HABIT_SECTIONS = f"{BASE_API_URL}/habit/sections"
HABIT_CHECKIN = f"{BASE_API_URL}/habit/{{{HABIT_ID}}}/checkin"
HABIT_CHECKINS = f"{BASE_API_URL}/habit/checkins"

# === Focus Scope ===
FOCUS = f"{BASE_API_URL}/focus"
FOCUS_ITEM = f"{BASE_API_URL}/focus/{{{FOCUS_ID}}}"

# === Preference Scope ===
PREFERENCES = f"{BASE_API_URL}/preference"

