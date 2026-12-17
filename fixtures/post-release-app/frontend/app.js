(function () {
  "use strict";

  var STATUS_VALUES = ["todo", "in-progress", "done"];
  var STATUS_LABELS = { "todo": "To do", "in-progress": "In progress", "done": "Done" };

  function $(id) { return document.getElementById(id); }

  var projectList = $("project-list");
  var projectsRegion = $("projects-region");
  var projectsLoading = $("projects-loading");
  var projectsBanner = $("projects-banner");
  var projectsBannerMessage = $("projects-banner-message");
  var projectsInitialError = $("projects-initial-error");
  var projectsInitialErrorMessage = $("projects-initial-error-message");
  var projectsEmpty = $("projects-empty");
  var projectsNoResults = $("projects-noresults");
  var projectSearchInput = $("project-search");
  var projectSelect = $("project-select");
  var projectTitle = $("project-title");
  var projectMeta = $("project-meta");
  var projectDescriptionText = $("project-description-text");
  var editProjectButton = $("edit-project-button");
  var saveStatus = $("save-status");
  var noProjectPanel = $("no-project-panel");
  var boardArea = $("board-area");
  var taskSearchInput = $("task-search");
  var taskStatusFilter = $("task-status-filter");
  var taskCountLine = $("task-count");
  var clearFiltersButton = $("clear-filters");
  var newTaskButton = $("new-task-button");
  var tasksRegion = $("tasks-region");
  var tasksLoading = $("tasks-loading");
  var tasksBanner = $("tasks-banner");
  var tasksBannerMessage = $("tasks-banner-message");
  var tasksInitialError = $("tasks-initial-error");
  var tasksInitialErrorMessage = $("tasks-initial-error-message");
  var tasksEmpty = $("tasks-empty");
  var tasksNoResults = $("tasks-noresults");
  var noResultsClearButton = $("noresults-clear");
  var board = $("board");

  var projectFormPanel = $("project-form-panel");
  var projectFormHeading = $("project-form-heading");
  var projectForm = $("project-form");
  var projectNameInput = $("project-name");
  var projectDescriptionInput = $("project-description");
  var projectFormError = $("project-form-error");

  var taskFormPanel = $("task-form-panel");
  var taskFormHeading = $("task-form-heading");
  var taskForm = $("task-form");
  var taskTitleInput = $("task-title");
  var taskDescriptionInput = $("task-description");
  var taskStatusInput = $("task-status");
  var taskFormError = $("task-form-error");

  var menuButton = $("menu-button");
  var rail = $("project-rail");
  var scrim = $("drawer-scrim");

  var projects = [];
  var selectedProjectId = null;
  var selectedProject = null;
  var tasks = [];
  var projectSearch = "";
  var taskSearch = "";
  var statusFilter = "";

  var projectsLoadedOnce = false;
  var tasksLoadedOnce = false;
  var projectsLoadingFlag = false;
  var tasksLoadingFlag = false;
  var projectsErrorMessage = null;
  var tasksErrorMessage = null;

  var projectsSeq = 0;
  var tasksSeq = 0;
  var projectSearchTimer = null;
  var taskSearchTimer = null;

  var projectFormMode = "create";
  var projectFormInvoker = null;
  var taskFormMode = "create";
  var taskFormInvoker = null;
  var editingTaskId = null;
  var pendingDeleteTaskId = null;

  function announce(message) {
    saveStatus.textContent = "";
    window.setTimeout(function () { saveStatus.textContent = message; }, 30);
  }

  function apiError(prefix, err) {
    var message = (err && err.message) ? err.message : (prefix + ".");
    return new Error(prefix + ": " + message);
  }

  function fetchJson(path, options) {
    var opts = options || {};
    opts.headers = Object.assign({ "Accept": "application/json" }, opts.headers || {});
    return fetch(path, opts).then(function (response) {
      return response.json().then(function (data) {
        if (!response.ok) {
          var serverMessage = (data && typeof data.error === "string" && data.error) ? data.error : ("status " + response.status);
          var err = new Error(serverMessage);
          err.status = response.status;
          throw err;
        }
        return data;
      }, function () {
        throw new Error("unexpected (non-JSON) response, status " + response.status);
      });
    }, function () {
      throw new Error("network failure — the server could not be reached");
    });
  }

  function projectsPath() {
    var q = projectSearch.trim();
    return q ? "/api/projects?q=" + encodeURIComponent(q) : "/api/projects";
  }

  function tasksPath() {
    var params = [];
    var q = taskSearch.trim();
    if (q) params.push("q=" + encodeURIComponent(q));
    if (statusFilter) params.push("status=" + encodeURIComponent(statusFilter));
    var base = "/api/projects/" + encodeURIComponent(String(selectedProjectId)) + "/tasks";
    return params.length ? base + "?" + params.join("&") : base;
  }

  function taskFilterActive() {
    return Boolean(taskSearch.trim() || statusFilter);
  }

  function countsOf(project) {
    var c = project && project.taskCounts ? project.taskCounts : {};
    return {
      total: typeof c.total === "number" ? c.total : 0,
      todo: typeof c.todo === "number" ? c.todo : 0,
      "in-progress": typeof c["in-progress"] === "number" ? c["in-progress"] : 0,
      done: typeof c.done === "number" ? c.done : 0
    };
  }

  function taskWord(count) { return count === 1 ? "task" : "tasks"; }

  function progressText(project) {
    var c = countsOf(project);
    if (c.total === 0) return "No tasks yet";
    var pct = Math.round((c.done / c.total) * 100);
    return c.done + " of " + c.total + " " + taskWord(c.total) + " done (" + pct + "%)";
  }

  function setHidden(el, hidden) { el.hidden = hidden; }

  function renderProjects() {
    var initialLoading = projectsLoadingFlag && !projectsLoadedOnce;
    var initialError = !projectsLoadingFlag && projectsErrorMessage && !projectsLoadedOnce;
    projectsRegion.setAttribute("aria-busy", projectsLoadingFlag ? "true" : "false");
    setHidden(projectsLoading, !initialLoading);
    setHidden(projectsInitialError, !initialError);
    if (initialError) projectsInitialErrorMessage.textContent = "Couldn't load projects. " + projectsErrorMessage;
    var refreshError = !initialLoading && !initialError && projectsErrorMessage && projectsLoadedOnce;
    setHidden(projectsBanner, !refreshError);
    if (refreshError) projectsBannerMessage.textContent = projectsErrorMessage;

    var hasProjects = projects.length > 0;
    var showEmpty = !initialLoading && !initialError && projectsLoadedOnce && !hasProjects && !projectSearch.trim();
    var showNoResults = !initialLoading && !initialError && projectsLoadedOnce && !hasProjects && Boolean(projectSearch.trim());
    setHidden(projectsEmpty, !showEmpty);
    setHidden(projectsNoResults, !showNoResults);
    projectList.textContent = "";
    setHidden(projectList, initialLoading || initialError || !hasProjects);

    projects.forEach(function (project) {
      var li = document.createElement("li");
      var button = document.createElement("button");
      button.type = "button";
      button.className = "rail-item";
      var isSelected = selectedProjectId !== null && Number(project.id) === Number(selectedProjectId);
      if (isSelected) button.setAttribute("aria-current", "true");
      button.dataset.projectId = String(project.id);
      button.setAttribute("aria-label", project.name + ". " + progressText(project) + (isSelected ? ". Selected project" : ""));

      var nameSpan = document.createElement("span");
      nameSpan.className = "rail-item-name";
      nameSpan.textContent = project.name;
      var metaSpan = document.createElement("span");
      metaSpan.className = "rail-item-meta rail-text";
      metaSpan.textContent = progressText(project);
      var track = document.createElement("span");
      track.className = "progress-track rail-text";
      track.setAttribute("aria-hidden", "true");
      var fill = document.createElement("span");
      fill.className = "progress-fill";
      var c = countsOf(project);
      var pct = c.total === 0 ? 0 : Math.round((c.done / c.total) * 100);
      fill.style.width = pct + "%";
      track.appendChild(fill);

      button.appendChild(nameSpan);
      button.appendChild(document.createTextNode(" "));
      button.appendChild(metaSpan);
      button.appendChild(track);
      button.addEventListener("click", function () {
        selectProject(Number(project.id), true);
        closeDrawer(true);
      });
      li.appendChild(button);
      projectList.appendChild(li);
    });

    renderProjectSelect();
  }

  function renderProjectSelect() {
    var previous = projectSelect.value;
    projectSelect.textContent = "";
    if (projects.length === 0) {
      var placeholder = document.createElement("option");
      placeholder.value = "";
      placeholder.textContent = "No projects";
      projectSelect.appendChild(placeholder);
      projectSelect.disabled = true;
    } else {
      projects.forEach(function (project) {
        var option = document.createElement("option");
        option.value = String(project.id);
        option.textContent = project.name;
        projectSelect.appendChild(option);
      });
      projectSelect.disabled = projectsLoadingFlag && !projectsLoadedOnce;
    }
    if (selectedProjectId !== null) {
      projectSelect.value = String(selectedProjectId);
    } else if (previous) {
      projectSelect.value = previous;
    }
  }

  function renderHeader() {
    var hasSelection = Boolean(selectedProject);
    editProjectButton.disabled = !hasSelection;
    if (!hasSelection) {
      projectTitle.textContent = "Northlight Projects";
      projectMeta.textContent = "";
      projectDescriptionText.textContent = "";
      $("summary-todo").textContent = "0";
      $("summary-in-progress").textContent = "0";
      $("summary-done").textContent = "0";
    } else {
      var c = countsOf(selectedProject);
      projectTitle.textContent = selectedProject.name;
      projectMeta.textContent = c.total + " " + taskWord(c.total) + ": " + c.todo + " to do, " + c["in-progress"] + " in progress, " + c.done + " done";
      projectDescriptionText.textContent = selectedProject.description || "";
      $("summary-todo").textContent = String(c.todo);
      $("summary-in-progress").textContent = String(c["in-progress"]);
      $("summary-done").textContent = String(c.done);
    }
    setHidden(noProjectPanel, hasSelection || !projectsLoadedOnce || projectsLoadingFlag);
    setHidden(boardArea, !hasSelection);
    newTaskButton.disabled = !hasSelection;
  }

  function columnEmptyText(status) {
    if (taskFilterActive()) return "No matching tasks in this column.";
    if (status === "todo") return "No to do tasks.";
    if (status === "in-progress") return "No in progress tasks.";
    return "No done tasks.";
  }

  function renderTasks() {
    var hasSelection = Boolean(selectedProject);
    var initialLoading = tasksLoadingFlag && !tasksLoadedOnce;
    var initialError = !tasksLoadingFlag && tasksErrorMessage && !tasksLoadedOnce && hasSelection;
    tasksRegion.setAttribute("aria-busy", tasksLoadingFlag ? "true" : "false");
    setHidden(tasksLoading, !initialLoading);
    setHidden(tasksInitialError, !initialError);
    if (initialError) tasksInitialErrorMessage.textContent = "Couldn't load tasks. " + tasksErrorMessage;
    var refreshError = !initialLoading && !initialError && tasksErrorMessage && tasksLoadedOnce;
    setHidden(tasksBanner, !refreshError);
    if (refreshError) tasksBannerMessage.textContent = tasksErrorMessage;

    var showEmpty = hasSelection && !initialLoading && !initialError && tasksLoadedOnce && tasks.length === 0 && !taskFilterActive();
    var showNoResults = hasSelection && !initialLoading && !initialError && tasksLoadedOnce && tasks.length === 0 && taskFilterActive();
    setHidden(tasksEmpty, !showEmpty);
    setHidden(tasksNoResults, !showNoResults);
    var showBoard = hasSelection && !initialLoading && !initialError && tasksLoadedOnce && tasks.length > 0;
    setHidden(board, !showBoard);

    var visibleCount = tasks.length;
    STATUS_VALUES.forEach(function (status) {
      var listEl = $("list-" + status);
      var emptyEl = $("column-empty-" + status);
      var headingEl = $("heading-text-" + status);
      var inColumn = tasks.filter(function (t) { return t.status === status; });
      headingEl.textContent = STATUS_LABELS[status] + " (" + inColumn.length + ")";
      listEl.textContent = "";
      inColumn.forEach(function (task) { listEl.appendChild(buildTaskCard(task)); });
      setHidden(emptyEl, inColumn.length !== 0);
      if (inColumn.length === 0) emptyEl.textContent = columnEmptyText(status);
    });

    var totalForCount = selectedProject ? countsOf(selectedProject).total : visibleCount;
    if (hasSelection && tasksLoadedOnce && !tasksLoadingFlag) {
      taskCountLine.textContent = taskFilterActive()
        ? "Showing " + visibleCount + " of " + totalForCount + " " + taskWord(totalForCount)
        : "Showing " + visibleCount + " " + taskWord(visibleCount);
    } else if (tasksLoadingFlag) {
      taskCountLine.textContent = "Loading tasks…";
    } else {
      taskCountLine.textContent = "";
    }

    var filtersActive = taskFilterActive();
    clearFiltersButton.disabled = !filtersActive;
    setHidden(clearFiltersButton, !filtersActive);
    var controlsDisabled = !hasSelection || initialLoading;
    taskSearchInput.disabled = controlsDisabled;
    taskStatusFilter.disabled = controlsDisabled;

    renderHeaderSelectionOnly();
  }

  function renderHeaderSelectionOnly() {
    if (selectedProject) {
      var c = countsOf(selectedProject);
      $("summary-todo").textContent = String(c.todo);
      $("summary-in-progress").textContent = String(c["in-progress"]);
      $("summary-done").textContent = String(c.done);
    }
  }

  function buildTaskCard(task) {
    var li = document.createElement("li");
    var article = document.createElement("article");
    article.className = "task-card";
    var headingId = "task-title-" + task.id;
    article.setAttribute("aria-labelledby", headingId);

    var heading = document.createElement("h3");
    heading.className = "task-title";
    heading.id = headingId;
    heading.textContent = task.title;
    article.appendChild(heading);

    if (task.description) {
      var desc = document.createElement("p");
      desc.className = "task-description";
      desc.textContent = task.description;
      article.appendChild(desc);
    }

    var controls = document.createElement("div");
    controls.className = "task-controls";

    var label = document.createElement("label");
    label.htmlFor = "task-status-" + task.id;
    label.appendChild(document.createTextNode("Status for "));
    var srTitle = document.createElement("span");
    srTitle.className = "sr-only";
    srTitle.textContent = task.title;
    label.appendChild(srTitle);

    var select = document.createElement("select");
    select.id = "task-status-" + task.id;
    select.dataset.taskId = String(task.id);
    select.dataset.action = "status";
    select.setAttribute("aria-label", "Status for " + task.title);
    STATUS_VALUES.forEach(function (value) {
      var option = document.createElement("option");
      option.value = value;
      option.textContent = STATUS_LABELS[value];
      if (value === task.status) option.selected = true;
      select.appendChild(option);
    });

    var editButton = document.createElement("button");
    editButton.type = "button";
    editButton.className = "btn-secondary";
    editButton.textContent = "Edit";
    editButton.dataset.taskId = String(task.id);
    editButton.dataset.action = "edit";
    editButton.setAttribute("aria-label", "Edit task: " + task.title);

    var deleteButton = document.createElement("button");
    deleteButton.type = "button";
    deleteButton.className = "btn-secondary btn-danger";
    deleteButton.textContent = "Delete";
    deleteButton.dataset.taskId = String(task.id);
    deleteButton.dataset.action = "delete";
    deleteButton.setAttribute("aria-label", "Delete task: " + task.title);

    controls.appendChild(label);
    controls.appendChild(select);
    controls.appendChild(editButton);
    controls.appendChild(deleteButton);
    article.appendChild(controls);

    var confirmBox = document.createElement("div");
    confirmBox.className = "delete-confirm";
    confirmBox.hidden = pendingDeleteTaskId !== Number(task.id);
    var confirmText = document.createElement("p");
    confirmText.textContent = "Delete \u201C" + task.title + "\u201D? This cannot be undone.";
    var confirmButton = document.createElement("button");
    confirmButton.type = "button";
    confirmButton.className = "btn-primary btn-danger-solid";
    confirmButton.textContent = "Confirm delete";
    confirmButton.dataset.taskId = String(task.id);
    confirmButton.dataset.action = "confirm-delete";
    confirmButton.setAttribute("aria-label", "Confirm delete task: " + task.title);
    var cancelButton = document.createElement("button");
    cancelButton.type = "button";
    cancelButton.className = "btn-secondary";
    cancelButton.textContent = "Cancel";
    cancelButton.dataset.taskId = String(task.id);
    cancelButton.dataset.action = "cancel-delete";
    cancelButton.setAttribute("aria-label", "Cancel deleting task: " + task.title);
    confirmBox.appendChild(confirmText);
    confirmBox.appendChild(confirmButton);
    confirmBox.appendChild(document.createTextNode(" "));
    confirmBox.appendChild(cancelButton);
    article.appendChild(confirmBox);

    li.appendChild(article);
    return li;
  }

  function focusTaskControl(taskId, action) {
    var selector = '[data-task-id="' + String(taskId) + '"][data-action="' + action + '"]';
    var target = board.querySelector(selector);
    if (target) target.focus();
  }

  function loadProjects(options) {
    var opts = options || {};
    var seq = ++projectsSeq;
    projectsLoadingFlag = true;
    renderProjects();
    return fetchJson(projectsPath())
      .then(function (data) {
        if (seq !== projectsSeq) return data;
        if (!Array.isArray(data)) throw new Error("unexpected response");
        projects = data;
        projectsLoadedOnce = true;
        projectsLoadingFlag = false;
        if (!opts.preserveError) projectsErrorMessage = null;
        renderProjects();
        if (!opts.skipAutoSelect && selectedProjectId === null && projects.length > 0) {
          selectProject(Number(projects[0].id), false);
        } else if (selectedProjectId !== null) {
          var match = projects.filter(function (p) { return Number(p.id) === Number(selectedProjectId); })[0];
          if (match) {
            selectedProject = match;
            renderHeader();
          }
        } else {
          renderHeader();
        }
        return data;
      })
      .catch(function (err) {
        if (seq !== projectsSeq) return null;
        projectsLoadingFlag = false;
        projectsErrorMessage = err.message || "Failed to load projects.";
        renderProjects();
        renderHeader();
        return null;
      });
  }

  function loadTasks(options) {
    var opts = options || {};
    if (!selectedProjectId) return Promise.resolve(null);
    var seq = ++tasksSeq;
    var forProjectId = selectedProjectId;
    tasksLoadingFlag = true;
    renderTasks();
    return fetchJson(tasksPath())
      .then(function (data) {
        if (seq !== tasksSeq || Number(forProjectId) !== Number(selectedProjectId)) return data;
        if (!Array.isArray(data)) throw new Error("unexpected response");
        tasks = data;
        tasksLoadedOnce = true;
        tasksLoadingFlag = false;
        if (!opts.preserveError) tasksErrorMessage = null;
        renderTasks();
        if (opts.focusTaskId) focusTaskControl(opts.focusTaskId, opts.focusAction || "status");
        return data;
      })
      .catch(function (err) {
        if (seq !== tasksSeq) return null;
        tasksLoadingFlag = false;
        tasksErrorMessage = err.message || "Failed to load tasks.";
        tasksLoadedOnce = tasksLoadedOnce; // keep last-good list if any
        renderTasks();
        if (opts.focusTaskId) focusTaskControl(opts.focusTaskId, opts.focusAction || "status");
        return null;
      });
  }

  function refreshSelectedProject(focusTaskId) {
    if (!selectedProjectId) return Promise.resolve(null);
    return fetchJson("/api/projects/" + encodeURIComponent(String(selectedProjectId)))
      .then(function (project) {
        selectedProject = project;
        var idx = -1;
        projects.forEach(function (p, i) { if (Number(p.id) === Number(project.id)) idx = i; });
        if (idx >= 0) projects[idx] = project;
        renderProjects();
        renderHeader();
        return project;
      })
      .catch(function () { return null; })
      .then(function () { return loadTasks({ focusTaskId: focusTaskId || null }); });
  }

  function selectProject(id, announceSelection) {
    selectedProjectId = id;
    selectedProject = null;
    tasks = [];
    tasksLoadedOnce = false;
    tasksErrorMessage = null;
    tasksLoadingFlag = false;
    pendingDeleteTaskId = null;
    closeTaskForm(false);
    renderProjects();
    renderHeader();
    renderTasks();
    var projectPromise = fetchJson("/api/projects/" + encodeURIComponent(String(id)))
      .then(function (project) {
        if (Number(selectedProjectId) !== Number(id)) return project;
        selectedProject = project;
        var idx = -1;
        projects.forEach(function (p, i) { if (Number(p.id) === Number(project.id)) idx = i; });
        if (idx >= 0) projects[idx] = project;
        renderProjects();
        renderHeader();
        if (announceSelection) announce("Selected project: " + project.name);
        return project;
      })
      .catch(function (err) {
        if (Number(selectedProjectId) !== Number(id)) return null;
        tasksErrorMessage = err.message || "Failed to load project.";
        var known = null;
        projects.forEach(function (p) { if (Number(p.id) === Number(id)) known = p; });
        if (known) { selectedProject = known; renderHeader(); }
        renderTasks();
        return null;
      });
    var tasksPromise = loadTasks();
    return Promise.all([projectPromise, tasksPromise]);
  }

  // --- Atomic error dismissal (Phase 5 L4 cure pattern) ---
  function clearProjectFormError() {
    projectFormError.textContent = "";
    projectFormError.hidden = true;
    projectNameInput.removeAttribute("aria-invalid");
    projectNameInput.removeAttribute("aria-describedby");
    projectDescriptionInput.removeAttribute("aria-invalid");
    projectDescriptionInput.removeAttribute("aria-describedby");
  }

  function showProjectFormError(message, field) {
    projectFormError.textContent = message;
    projectFormError.hidden = false;
    if (field) {
      field.setAttribute("aria-invalid", "true");
      field.setAttribute("aria-describedby", "project-form-error");
      field.focus();
    }
  }

  function clearTaskFormError() {
    taskFormError.textContent = "";
    taskFormError.hidden = true;
    taskTitleInput.removeAttribute("aria-invalid");
    taskTitleInput.removeAttribute("aria-describedby");
    taskDescriptionInput.removeAttribute("aria-invalid");
    taskDescriptionInput.removeAttribute("aria-describedby");
    taskStatusInput.removeAttribute("aria-invalid");
    taskStatusInput.removeAttribute("aria-describedby");
  }

  function showTaskFormError(message, field) {
    taskFormError.textContent = message;
    taskFormError.hidden = false;
    if (field) {
      field.setAttribute("aria-invalid", "true");
      field.setAttribute("aria-describedby", "task-form-error");
      field.focus();
    }
  }

  function validateProjectForm() {
    var name = projectNameInput.value.trim();
    var description = projectDescriptionInput.value.trim();
    if (!name) { showProjectFormError("Name is required.", projectNameInput); return null; }
    if (name.length > 200) { showProjectFormError("Name must be at most 200 characters.", projectNameInput); return null; }
    if (description.length > 2000) { showProjectFormError("Description must be at most 2000 characters.", projectDescriptionInput); return null; }
    return { name: name, description: description };
  }

  function validateTaskForm() {
    var title = taskTitleInput.value.trim();
    var description = taskDescriptionInput.value.trim();
    var status = taskStatusInput.value;
    if (!title) { showTaskFormError("Title is required.", taskTitleInput); return null; }
    if (title.length > 200) { showTaskFormError("Title must be at most 200 characters.", taskTitleInput); return null; }
    if (description.length > 2000) { showTaskFormError("Description must be at most 2000 characters.", taskDescriptionInput); return null; }
    if (STATUS_VALUES.indexOf(status) === -1) { showTaskFormError("Status must be one of: todo, in-progress, done.", taskStatusInput); return null; }
    return { title: title, description: description, status: status };
  }

  function openProjectForm(mode, invoker) {
    projectFormMode = mode;
    projectFormInvoker = invoker || null;
    clearProjectFormError();
    if (mode === "edit" && selectedProject) {
      projectFormHeading.textContent = "Edit project";
      projectNameInput.value = selectedProject.name || "";
      projectDescriptionInput.value = selectedProject.description || "";
    } else {
      projectFormHeading.textContent = "Create project";
      projectNameInput.value = "";
      projectDescriptionInput.value = "";
    }
    projectFormPanel.hidden = false;
    projectFormHeading.focus();
  }

  function closeProjectForm(returnFocus) {
    projectFormPanel.hidden = true;
    clearProjectFormError();
    if (returnFocus && projectFormInvoker) projectFormInvoker.focus();
    projectFormInvoker = null;
  }

  function openTaskForm(mode, invoker, task) {
    taskFormMode = mode;
    taskFormInvoker = invoker || null;
    editingTaskId = task ? Number(task.id) : null;
    clearTaskFormError();
    if (mode === "edit" && task) {
      taskFormHeading.textContent = "Edit task";
      taskTitleInput.value = task.title || "";
      taskDescriptionInput.value = task.description || "";
      taskStatusInput.value = task.status || "todo";
    } else {
      taskFormHeading.textContent = "Create task";
      taskTitleInput.value = "";
      taskDescriptionInput.value = "";
      taskStatusInput.value = "todo";
    }
    taskFormPanel.hidden = false;
    taskFormHeading.focus();
  }

  function closeTaskForm(returnFocus) {
    var wasOpen = !taskFormPanel.hidden;
    taskFormPanel.hidden = true;
    clearTaskFormError();
    editingTaskId = null;
    if (returnFocus && wasOpen && taskFormInvoker) taskFormInvoker.focus();
    taskFormInvoker = null;
  }

  projectNameInput.addEventListener("input", clearProjectFormError);
  projectDescriptionInput.addEventListener("input", clearProjectFormError);
  taskTitleInput.addEventListener("input", clearTaskFormError);
  taskDescriptionInput.addEventListener("input", clearTaskFormError);
  taskStatusInput.addEventListener("change", clearTaskFormError);

  $("new-project-button").addEventListener("click", function (event) { openProjectForm("create", event.currentTarget); });
  $("no-project-create").addEventListener("click", function (event) { openProjectForm("create", event.currentTarget); });
  editProjectButton.addEventListener("click", function (event) { if (selectedProject) openProjectForm("edit", event.currentTarget); });
  $("project-cancel").addEventListener("click", function () { closeProjectForm(true); });

  newTaskButton.addEventListener("click", function (event) { if (selectedProjectId) openTaskForm("create", event.currentTarget, null); });
  $("task-cancel").addEventListener("click", function () { closeTaskForm(true); });

  projectForm.addEventListener("submit", function (event) {
    event.preventDefault();
    var values = validateProjectForm();
    if (!values) return;
    clearProjectFormError();
    var isCreate = projectFormMode === "create";
    var path = isCreate
      ? "/api/projects"
      : "/api/projects/" + encodeURIComponent(String(selectedProjectId));
    fetchJson(path, {
      method: isCreate ? "POST" : "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(values)
    }).then(function (project) {
      var invoker = projectFormInvoker;
      projectFormPanel.hidden = true;
      clearProjectFormError();
      projectFormInvoker = null;
      if (isCreate) {
        projectSearch = "";
        projectSearchInput.value = "";
        selectedProjectId = Number(project.id);
        selectedProject = project;
        announce("Project created: " + project.name);
        return loadProjects({ skipAutoSelect: true }).then(function () {
          return selectProject(Number(project.id), false);
        }).then(function () {
          if (invoker) invoker.focus();
          announce("Project created: " + project.name);
        });
      }
      selectedProject = project;
      announce("Project updated: " + project.name);
      return loadProjects({ skipAutoSelect: true }).then(function () {
        renderHeader();
        if (invoker && !invoker.disabled) invoker.focus(); else editProjectButton.focus();
      });
    }).catch(function (err) {
      showProjectFormError(err.message || "Failed to save project.", null);
      projectNameInput.focus();
    });
  });

  taskForm.addEventListener("submit", function (event) {
    event.preventDefault();
    var values = validateTaskForm();
    if (!values) return;
    clearTaskFormError();
    var isCreate = taskFormMode === "create";
    var path = isCreate
      ? "/api/projects/" + encodeURIComponent(String(selectedProjectId)) + "/tasks"
      : "/api/projects/" + encodeURIComponent(String(selectedProjectId)) + "/tasks/" + encodeURIComponent(String(editingTaskId));
    fetchJson(path, {
      method: isCreate ? "POST" : "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(values)
    }).then(function (task) {
      var invoker = taskFormInvoker;
      var wasEdit = !isCreate;
      var savedId = Number(task.id);
      taskFormPanel.hidden = true;
      clearTaskFormError();
      taskFormInvoker = null;
      editingTaskId = null;
      announce(isCreate ? "Task created: " + task.title : "Task updated: " + task.title);
      return refreshSelectedProject(null).then(function () {
        if (wasEdit) {
          focusTaskControl(savedId, "edit");
        } else if (invoker) {
          invoker.focus();
        }
        announce(isCreate ? "Task created: " + task.title : "Task updated: " + task.title);
      });
    }).catch(function (err) {
      showTaskFormError(err.message || "Failed to save task.", null);
      taskTitleInput.focus();
    });
  });

  function onTaskStatusChange(taskId, newStatus, selectEl) {
    var task = null;
    tasks.forEach(function (t) { if (Number(t.id) === Number(taskId)) task = t; });
    if (!task) return;
    selectEl.disabled = true;
    fetchJson("/api/projects/" + encodeURIComponent(String(selectedProjectId)) + "/tasks/" + encodeURIComponent(String(taskId)), {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status: newStatus })
    }).then(function (updated) {
      announce("Task " + updated.title + " moved to " + STATUS_LABELS[updated.status]);
      return refreshSelectedProject(updated.id);
    }).then(function () {
      announce("Task moved to " + STATUS_LABELS[newStatus]);
    }).catch(function (err) {
      tasksErrorMessage = err.message || "Failed to update task status.";
      selectEl.disabled = false;
      // Re-GET restores the server value; preserveError keeps this error visible.
      loadTasks({ preserveError: true, focusTaskId: taskId, focusAction: "status" });
      announce("Status change failed. " + tasksErrorMessage);
    });
  }

  function onTaskDelete(taskId) {
    var task = null;
    tasks.forEach(function (t) { if (Number(t.id) === Number(taskId)) task = t; });
    fetchJson("/api/projects/" + encodeURIComponent(String(selectedProjectId)) + "/tasks/" + encodeURIComponent(String(taskId)), {
      method: "DELETE"
    }).then(function () {
      pendingDeleteTaskId = null;
      announce("Task deleted: " + (task ? task.title : taskId));
      return refreshSelectedProject(null);
    }).then(function () {
      newTaskButton.focus();
    }).catch(function (err) {
      pendingDeleteTaskId = null;
      tasksErrorMessage = err.message || "Failed to delete task.";
      loadTasks({ preserveError: true, focusTaskId: taskId, focusAction: "delete" });
    });
  }

  board.addEventListener("change", function (event) {
    var target = event.target;
    if (target && target.dataset && target.dataset.action === "status") {
      onTaskStatusChange(target.dataset.taskId, target.value, target);
    }
  });

  board.addEventListener("click", function (event) {
    var target = event.target;
    if (!target || !target.dataset || !target.dataset.action) return;
    var action = target.dataset.action;
    var taskId = Number(target.dataset.taskId);
    var task = null;
    tasks.forEach(function (t) { if (Number(t.id) === taskId) task = t; });
    if (action === "edit" && task) {
      openTaskForm("edit", target, task);
    } else if (action === "delete") {
      pendingDeleteTaskId = taskId;
      renderTasks();
      focusTaskControl(taskId, "confirm-delete");
    } else if (action === "cancel-delete") {
      pendingDeleteTaskId = null;
      renderTasks();
      focusTaskControl(taskId, "delete");
    } else if (action === "confirm-delete") {
      onTaskDelete(taskId);
    }
  });

  function scheduleProjectSearch() {
    window.clearTimeout(projectSearchTimer);
    projectSearchTimer = window.setTimeout(function () {
      projectSearch = projectSearchInput.value;
      loadProjects({ skipAutoSelect: false });
    }, 300);
  }

  function scheduleTaskSearch() {
    window.clearTimeout(taskSearchTimer);
    taskSearchTimer = window.setTimeout(function () {
      taskSearch = taskSearchInput.value;
      loadTasks();
    }, 300);
  }

  projectSearchInput.addEventListener("input", scheduleProjectSearch);
  projectSearchInput.addEventListener("keydown", function (event) {
    if (event.key === "Enter") {
      event.preventDefault();
      window.clearTimeout(projectSearchTimer);
      projectSearch = projectSearchInput.value;
      loadProjects({ skipAutoSelect: false });
    }
  });

  taskSearchInput.addEventListener("input", scheduleTaskSearch);
  taskSearchInput.addEventListener("keydown", function (event) {
    if (event.key === "Enter") {
      event.preventDefault();
      window.clearTimeout(taskSearchTimer);
      taskSearch = taskSearchInput.value;
      loadTasks();
    }
  });

  taskStatusFilter.addEventListener("change", function () {
    statusFilter = taskStatusFilter.value;
    loadTasks();
  });

  function clearTaskFilters(moveFocusToSearch) {
    taskSearch = "";
    taskSearchInput.value = "";
    statusFilter = "";
    taskStatusFilter.value = "";
    loadTasks().then(function () {
      var total = selectedProject ? countsOf(selectedProject).total : tasks.length;
      announce("Filters cleared — showing all " + total + " " + taskWord(total));
      if (moveFocusToSearch) taskSearchInput.focus();
    });
  }

  clearFiltersButton.addEventListener("click", function () { clearTaskFilters(true); });
  noResultsClearButton.addEventListener("click", function () { clearTaskFilters(false); });

  projectSelect.addEventListener("change", function () {
    if (projectSelect.value) {
      selectProject(Number(projectSelect.value), true);
      closeDrawer(true);
    }
  });

  $("projects-retry").addEventListener("click", function () { loadProjects(); });
  $("projects-banner-retry").addEventListener("click", function () { loadProjects(); });
  $("tasks-retry").addEventListener("click", function () { loadTasks(); });
  $("tasks-banner-retry").addEventListener("click", function () { loadTasks(); });

  function openDrawer() {
    rail.classList.add("drawer-open");
    scrim.hidden = false;
    menuButton.setAttribute("aria-expanded", "true");
    var first = $("new-project-button");
    if (first) first.focus();
  }

  function closeDrawer(focusBack) {
    if (!rail.classList.contains("drawer-open")) return;
    rail.classList.remove("drawer-open");
    scrim.hidden = true;
    menuButton.setAttribute("aria-expanded", "false");
    if (focusBack) menuButton.focus();
  }

  menuButton.addEventListener("click", function () {
    if (rail.classList.contains("drawer-open")) closeDrawer(false);
    else openDrawer();
  });

  scrim.addEventListener("click", function () { closeDrawer(true); });

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && rail.classList.contains("drawer-open")) {
      closeDrawer(true);
    }
  });

  if (window.matchMedia) {
    var desktopQuery = window.matchMedia("(min-width: 768px)");
    var onQueryChange = function (event) { if (event.matches) closeDrawer(false); };
    if (desktopQuery.addEventListener) desktopQuery.addEventListener("change", onQueryChange);
    else if (desktopQuery.addListener) desktopQuery.addListener(onQueryChange);
  }

  renderProjects();
  renderHeader();
  renderTasks();
  loadProjects().catch(function () { /* error state already rendered */ });
})();
