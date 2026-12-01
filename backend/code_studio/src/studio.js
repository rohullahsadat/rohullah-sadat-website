import {
    autocompletion,
    acceptCompletion,
    snippet
} from "@codemirror/autocomplete";

import {
    abbreviationTracker,
    expandAbbreviation
} from "@emmetio/codemirror6-plugin";

import {
    EditorView,
    keymap,
    lineNumbers,
    highlightActiveLine
} from "@codemirror/view";

import {
    EditorState,
    Prec
} from "@codemirror/state";


import {
    defaultKeymap,
    history,
    historyKeymap
} from "@codemirror/commands";

import {
    syntaxHighlighting,
    defaultHighlightStyle,
    indentOnInput
} from "@codemirror/language";

import { html } from "@codemirror/lang-html";
import { css } from "@codemirror/lang-css";
import { javascript } from "@codemirror/lang-javascript";
import { python } from "@codemirror/lang-python";
import { oneDark } from "@codemirror/theme-one-dark";


/* =========================================================
   STORAGE
========================================================= */

const STORAGE_KEY = "code-studio-project-v2";
const LEGACY_STORAGE_KEY = "code-studio-files";

const initialFiles = {
    "Frontend/index.html": `<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Code Studio</title>
</head>
<body>
<h1>Hello, Code Studio!</h1>
<p>Start building something amazing.</p>
</body>
</html>`,

    "Frontend/css/style.css": `body {
    background: #101827;
    color: white;
    font-family: Arial, sans-serif;
    padding: 40px;
}

h1 {
    color: #8b7cff;
}`,

    "Frontend/js/script.js": `console.log("Welcome to Code Studio!");`,

    "Python/main.py": `name = "Developer"
print(f"Hello, {name}!")`
};

const initialFolders = [
    "Frontend",
    "Frontend/css",
    "Frontend/js",
    "Frontend/images",
    "Python",
    "Python/modules"
];

let projects = [];
let activeProjectId = "";
let files = {};
let folders = [];
let activeFile = "";
let entryPoint = "";
let selectedFolder = "";
renderEntryPointSelector();

let editorView = null;
let pyodideInstance = null;
let pyodideLoading = null;

let autoSaveTimer = null;
const AUTO_SAVE_DELAY = 700;


/* =========================================================
   DOM ELEMENTS
========================================================= */

const editorElement = document.getElementById("code-editor");
const fileList = document.getElementById("file-list");
const tabsElement = document.getElementById("editor-tabs");
const languageElement = document.getElementById("current-language");

const projectSelector = document.getElementById("project-selector");
const projectNameElement = document.getElementById("active-project-name");


/* =========================================================
   THEME MANAGEMENT
========================================================= */

const THEME_STORAGE_KEY = "code-studio-theme";

const lightEditorTheme = EditorView.theme({
    "&": {
        backgroundColor: "#ffffff",
        color: "#202637"
    },
    ".cm-content": {
        caretColor: "#202637"
    },
    ".cm-cursor": {
        borderLeftColor: "#202637"
    },
    ".cm-selectionBackground, &.cm-focused .cm-selectionBackground": {
        backgroundColor: "#c9d5ff"
    },
    ".cm-gutters": {
        backgroundColor: "#f1f3f8",
        color: "#778197",
        border: "none"
    },
    ".cm-activeLine": {
        backgroundColor: "#f4f6fb"
    },
    ".cm-activeLineGutter": {
        backgroundColor: "#e8ebf3"
    },
    ".cm-line": {
        color: "#202637"
    }
}, { dark: false });


function getCurrentTheme() {
    return document.getElementById("code-studio")?.dataset.theme || "dark";
}


function applyTheme(theme) {
    const app = document.getElementById("code-studio");

    if (!app) return;

    const selectedTheme = theme === "light" ? "light" : "dark";

    app.dataset.theme = selectedTheme;

    const icon = document.getElementById("theme-icon");
    const label = document.getElementById("theme-label");
    const button = document.getElementById("toggle-theme");

    if (icon) {
        icon.textContent = selectedTheme === "dark" ? "☀" : "☾";
    }

    if (label) {
        label.textContent = selectedTheme === "dark" ? "Light" : "Dark";
    }

    if (button) {
        const nextTheme = selectedTheme === "dark" ? "light" : "dark";

        button.setAttribute(
            "aria-label",
            `Switch to ${nextTheme} mode`
        );

        button.title = `Switch to ${nextTheme} mode`;
    }
}


function initializeTheme() {
    let savedTheme = "dark";

    try {
        const storedTheme = localStorage.getItem(THEME_STORAGE_KEY);

        if (storedTheme === "light" || storedTheme === "dark") {
            savedTheme = storedTheme;
        }
    } catch (error) {
        console.warn("Could not read saved theme:", error);
    }

    applyTheme(savedTheme);

    document.getElementById("toggle-theme")?.addEventListener("click", () => {
        const nextTheme = getCurrentTheme() === "dark" ? "light" : "dark";

        applyTheme(nextTheme);

        try {
            localStorage.setItem(THEME_STORAGE_KEY, nextTheme);
        } catch (error) {
            console.warn("Could not save theme:", error);
        }

        if (activeFile) {
            createEditor(activeFile);
        }
    });
}



/* =========================================================
   PROJECT HELPERS
========================================================= */

function createId() {
    return "project-" +
        Date.now().toString(36) +
        "-" +
        Math.random().toString(36).slice(2, 8);
}

function createProject(name = "Untitled Project") {
    return {
        id: createId(),
        name,
        files: { ...initialFiles },
        folders: [...initialFolders],
        activeFile: "Frontend/index.html",
        entryPoint: "Frontend/index.html"
    };
}
function getActiveProject() {
    return projects.find(project => project.id === activeProjectId) || null;
}
function setActiveProjectData(project) {
    files = project.files;
    folders = project.folders;
    activeFile = project.activeFile || Object.keys(files)[0] || "";

    const htmlFiles = Object.keys(files).filter(path =>
        [".html", ".htm"].includes(getExtension(path))
    );

    entryPoint = htmlFiles.includes(project.entryPoint)
        ? project.entryPoint
        : htmlFiles.includes("Frontend/index.html")
            ? "Frontend/index.html"
            : htmlFiles[0] || "";

    selectedFolder = "";
}
function updateActiveProjectData() {
    const project = getActiveProject();

    if (!project) return;

    project.files = files;
    project.folders = folders;
    project.activeFile = activeFile;

    const htmlFiles = Object.keys(files).filter(path =>
        [".html", ".htm"].includes(getExtension(path))
    );

    if (!htmlFiles.includes(entryPoint)) {
        entryPoint = htmlFiles.includes("Frontend/index.html")
            ? "Frontend/index.html"
            : htmlFiles[0] || "";
    }

    project.entryPoint = entryPoint;
}
function updateProjectHeader() {
    const project = getActiveProject();

    if (projectNameElement) {
        projectNameElement.textContent = project
            ? project.name
            : "Untitled Project";
    }

    if (projectSelector && project) {
        projectSelector.value = project.id;
    }
}

function renderProjectSelector() {
    if (!projectSelector) return;

    projectSelector.innerHTML = "";

    projects.forEach(project => {
        const option = document.createElement("option");

        option.value = project.id;
        option.textContent = project.name;

        projectSelector.appendChild(option);
    });

    projectSelector.value = activeProjectId;
    updateProjectHeader();
}


function renderEntryPointSelector() {
    const selector = document.getElementById("entry-point-selector");

    if (!selector) return;

    const htmlFiles = Object.keys(files)
        .filter(path =>
            [".html", ".htm"].includes(getExtension(path))
        )
        .sort((a, b) => a.localeCompare(b));

    selector.innerHTML = "";

    if (htmlFiles.length === 0) {
        const option = document.createElement("option");

        option.value = "";
        option.textContent = "No HTML files";

        selector.appendChild(option);
        selector.disabled = true;

        entryPoint = "";
        updateActiveProjectData();

        return;
    }

    selector.disabled = false;

    htmlFiles.forEach(path => {
        const option = document.createElement("option");

        option.value = path;
        option.textContent = path;

        selector.appendChild(option);
    });

    if (!htmlFiles.includes(entryPoint)) {
        entryPoint = htmlFiles.includes("Frontend/index.html")
            ? "Frontend/index.html"
            : htmlFiles[0];
    }

    selector.value = entryPoint;

    updateActiveProjectData();
}

/* =========================================================
   PATH HELPERS
========================================================= */

function getParentPath(path) {
    const index = path.lastIndexOf("/");
    return index === -1 ? "" : path.substring(0, index);
}

function getBaseName(path) {
    return path.split("/").pop();
}

function getExtension(path) {
    const name = getBaseName(path);
    const index = name.lastIndexOf(".");

    return index === -1 ? "" : name.substring(index).toLowerCase();
}

function getLanguageName(path) {
    const extension = getExtension(path);

    const languages = {
        ".html": "HTML",
        ".htm": "HTML",
        ".css": "CSS",
        ".js": "JavaScript",
        ".mjs": "JavaScript",
        ".cjs": "JavaScript",
        ".py": "Python",
        ".json": "JSON",
        ".md": "Markdown",
        ".xml": "XML",
        ".txt": "Plain Text"
    };

    return languages[extension] || "Plain Text";
}

function getLanguageExtension(path) {
    const extension = getExtension(path);

    if (extension === ".html" || extension === ".htm") return html;
    if (extension === ".css") return css;

    if (
        extension === ".js" ||
        extension === ".mjs" ||
        extension === ".cjs"
    ) {
        return javascript;
    }

    if (extension === ".py") return python;

    return null;
}

function isPythonFile(path) {
    return getExtension(path) === ".py";
}

function isFrontendFile(path) {
    return path.startsWith("Frontend/");
}


/* =========================================================
   STORAGE AND MIGRATION
========================================================= */

function ensureProjectFolders(projectFiles, projectFolders) {
    const required = [
        "Frontend",
        "Frontend/css",
        "Frontend/js",
        "Frontend/images",
        "Python",
        "Python/modules"
    ];

    required.forEach(path => {
        if (!projectFolders.includes(path)) {
            projectFolders.push(path);
        }
    });

    Object.keys(projectFiles).forEach(path => {
        let parent = getParentPath(path);

        while (parent) {
            if (!projectFolders.includes(parent)) {
                projectFolders.push(parent);
            }

            parent = getParentPath(parent);
        }
    });
}

function normalizeProject(project) {
    if (
        !project ||
        typeof project !== "object" ||
        !project.files ||
        typeof project.files !== "object" ||
        Array.isArray(project.files)
    ) {
        return null;
    }

    const normalized = {
        id: typeof project.id === "string" && project.id
            ? project.id
            : createId(),

        name: typeof project.name === "string" && project.name.trim()
            ? project.name.trim()
            : "Untitled Project",

        files: project.files,

        folders: Array.isArray(project.folders)
            ? project.folders
            : [],

        activeFile: typeof project.activeFile === "string"
            ? project.activeFile
            : "",

        entryPoint: typeof project.entryPoint === "string"
            ? project.entryPoint
            : ""
    };

    ensureProjectFolders(normalized.files, normalized.folders);

    if (!Object.prototype.hasOwnProperty.call(
        normalized.files,
        normalized.activeFile
    )) {
        normalized.activeFile = Object.keys(normalized.files)[0] || "";
    }

    const htmlFiles = Object.keys(normalized.files).filter(path =>
        [".html", ".htm"].includes(getExtension(path))
    );

    if (!htmlFiles.includes(normalized.entryPoint)) {
        normalized.entryPoint = htmlFiles.includes("Frontend/index.html")
            ? "Frontend/index.html"
            : htmlFiles[0] || "";
    }

    return normalized;
}

function migrateOldProject(saved) {
    if (
        !saved ||
        typeof saved !== "object" ||
        !saved.files ||
        typeof saved.files !== "object" ||
        Array.isArray(saved.files)
    ) {
        return null;
    }

    const project = {
        id: createId(),
        name: "My First Project",
        files: saved.files,
        folders: Array.isArray(saved.folders)
            ? saved.folders
            : [],
        activeFile: saved.activeFile || ""
    };

    ensureProjectFolders(project.files, project.folders);

   if (!Object.prototype.hasOwnProperty.call(project.files, project.activeFile)) {
        project.activeFile =
            project.files["Frontend/index.html"]
                ? "Frontend/index.html"
                : Object.keys(project.files)[0] || "";
    }

    return project;
}

function migrateLegacyFiles() {
    const legacy = localStorage.getItem(LEGACY_STORAGE_KEY);

    if (!legacy) return null;

    try {
        const oldFiles = JSON.parse(legacy);

        if (
            !oldFiles ||
            typeof oldFiles !== "object" ||
            Array.isArray(oldFiles)
        ) {
            return null;
        }

        const migratedFiles = {};

        Object.entries(oldFiles).forEach(([name, content]) => {
            if (name === "index.html") {
                migratedFiles["Frontend/index.html"] = content;
            } else if (name === "style.css") {
                migratedFiles["Frontend/css/style.css"] = content;
            } else if (name === "script.js") {
                migratedFiles["Frontend/js/script.js"] = content;
            } else if (name === "main.py") {
                migratedFiles["Python/main.py"] = content;
            } else {
                migratedFiles[name] = content;
            }
        });

        const project = {
            id: createId(),
            name: "My First Project",
            files: migratedFiles,
            folders: [...initialFolders],
            activeFile: migratedFiles["Frontend/index.html"]
                ? "Frontend/index.html"
                : Object.keys(migratedFiles)[0] || ""
        };

        ensureProjectFolders(project.files, project.folders);

        return project;

    } catch (error) {
        console.error("Legacy project migration failed:", error);
        return null;
    }
}

function loadFiles() {
    try {
        const saved = localStorage.getItem(STORAGE_KEY);

        if (saved) {
            const data = JSON.parse(saved);

            // New multi-project format.
            if (data && Array.isArray(data.projects)) {
                projects = data.projects
                    .map(normalizeProject)
                    .filter(Boolean);

                activeProjectId = data.activeProjectId || "";

                if (!projects.length) {
                    projects = [createProject("My First Project")];
                }

                if (!projects.some(project => project.id === activeProjectId)) {
                    activeProjectId = projects[0].id;
                }

                setActiveProjectData(getActiveProject());
                return;
            }

            // Previous single-project format.
            const oldProject = migrateOldProject(data);

            if (oldProject) {
                projects = [oldProject];
                activeProjectId = oldProject.id;

                setActiveProjectData(oldProject);
                saveFiles();

                return;
            }
        }

        // Older flat-file format.
        const legacyProject = migrateLegacyFiles();

        if (legacyProject) {
            projects = [legacyProject];
            activeProjectId = legacyProject.id;
        } else {
            const firstProject = createProject("My First Project");

            projects = [firstProject];
            activeProjectId = firstProject.id;
        }

        setActiveProjectData(getActiveProject());
        saveFiles();

    } catch (error) {
        console.error("Could not load Code Studio projects:", error);

        // Do not overwrite existing storage if parsing fails.
        if (!projects.length) {
            const firstProject = createProject("My First Project");

            projects = [firstProject];
            activeProjectId = firstProject.id;

            setActiveProjectData(firstProject);
        }
    }
}

function syncEditorToFiles() {
    if (
        editorView &&
        activeFile &&
        files[activeFile] !== undefined
    ) {
        files[activeFile] = editorView.state.doc.toString();
    }
}

function scheduleAutoSave() {
    if (autoSaveTimer) {
        clearTimeout(autoSaveTimer);
    }

    autoSaveTimer = setTimeout(() => {
        autoSaveTimer = null;
        saveFiles();
    }, AUTO_SAVE_DELAY);
}

function saveFiles() {
    if (autoSaveTimer) {
        clearTimeout(autoSaveTimer);
        autoSaveTimer = null;
    }

    syncEditorToFiles();
    updateActiveProjectData();

    try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify({
            version: 3,
            projects,
            activeProjectId
        }));
    } catch (error) {
        console.error("Could not save Code Studio projects:", error);
        alert("Could not save your projects. Browser storage may be full.");
    }
}
/* =========================================================
   PROJECT MANAGEMENT
========================================================= */

function switchProject(projectId) {
    const project = projects.find(item => item.id === projectId);

    if (!project || project.id === activeProjectId) return;

    saveFiles();

    if (editorView) {
        editorView.destroy();
        editorView = null;
    }

    activeProjectId = project.id;
    setActiveProjectData(project);

    renderProjectSelector();
    renderFiles();
    renderTab();

    if (activeFile) {
        createEditor(activeFile);
    } else {
        editorElement.innerHTML = "";
    }

    saveFiles();
}

function createNewProject() {
    const name = prompt("Enter project name:", "New Project");

    if (!name || !name.trim()) return;

    saveFiles();

    const project = createProject(name.trim());

    projects.push(project);

    switchProject(project.id);
}

function renameProject() {
    const project = getActiveProject();

    if (!project) return;

    const name = prompt("Enter new project name:", project.name);

    if (!name || !name.trim()) return;

    project.name = name.trim();

    saveFiles();
    renderProjectSelector();
}

function deleteProject() {
    const project = getActiveProject();

    if (!project) return;

    if (!confirm(`Delete project "${project.name}" and all its files?`)) {
        return;
    }

    if (editorView) {
        editorView.destroy();
        editorView = null;
    }

    projects = projects.filter(item => item.id !== project.id);

    if (!projects.length) {
        const newProject = createProject("My First Project");
        projects.push(newProject);
    }

    activeProjectId = projects[0].id;

    setActiveProjectData(getActiveProject());

    renderProjectSelector();
    renderFiles();
    renderTab();

    if (activeFile) {
        createEditor(activeFile);
    } else {
        editorElement.innerHTML = "";
    }

    saveFiles();
}


/* =========================================================
   FILE ICONS
========================================================= */

function createFileIcon(path) {
    const icon = document.createElement("span");
    icon.className = "file-icon";

    const extension = getExtension(path);

    const icons = {
        ".html": "H",
        ".htm": "H",
        ".css": "C",
        ".js": "JS",
        ".mjs": "JS",
        ".cjs": "JS",
        ".py": "Py",
        ".json": "{}",
        ".md": "M",
        ".txt": "T"
    };

    icon.textContent = icons[extension] || "F";

    return icon;
}


/* =========================================================
   EXPLORER TREE
========================================================= */

function createActionButton(label, title, callback) {
    const button = document.createElement("button");

    button.type = "button";
    button.className = "studio-tree-action";
    button.textContent = label;
    button.title = title;

    button.addEventListener("click", event => {
        event.stopPropagation();
        callback();
    });

    return button;
}


/* =========================================================
   CONTEXT MENU
========================================================= */

let activeContextMenu = null;

function closeContextMenu() {
    if (activeContextMenu) {
        activeContextMenu.remove();
        activeContextMenu = null;
    }
}

function showContextMenu(event, items) {
    event.preventDefault();
    event.stopPropagation();

    closeContextMenu();

    const menu = document.createElement("div");
    menu.className = "studio-context-menu";

    items.forEach(item => {
        if (item.separator) {
            const separator = document.createElement("div");
            separator.className = "studio-context-menu-separator";
            menu.appendChild(separator);
            return;
        }

        const button = document.createElement("button");
        button.type = "button";
        button.className = "studio-context-menu-item";
        button.textContent = item.label;

        if (item.danger) {
            button.classList.add("danger");
        }

        button.addEventListener("click", () => {
            closeContextMenu();
            item.action();
        });

        menu.appendChild(button);
    });

    document.body.appendChild(menu);
    activeContextMenu = menu;

    const menuRect = menu.getBoundingClientRect();

    const left = Math.min(
        event.clientX,
        window.innerWidth - menuRect.width - 8
    );

    const top = Math.min(
        event.clientY,
        window.innerHeight - menuRect.height - 8
    );

    menu.style.left = `${Math.max(8, left)}px`;
    menu.style.top = `${Math.max(8, top)}px`;
}

function getFileContextMenuItems(filePath) {
    const parentPath = getParentPath(filePath);

    return [
        {
            label: "Open",
            action: () => openFile(filePath)
        },
        {
            label: "New File",
            action: () => createNewFile(parentPath)
        },
        {
            label: "New Folder",
            action: () => createNewFolder(parentPath)
        },
        { separator: true },
        {
            label: "Rename",
            action: () => renameFile(filePath)
        },
        {
            label: "Copy",
            action: () => duplicateFile(filePath)
        },
        {
            label: "Copy Path",
            action: () => copyFilePath(filePath)
        },
        { separator: true },
        {
            label: "Delete",
            danger: true,
            action: () => deleteFile(filePath)
        }
    ];
}

function getFolderContextMenuItems(folderPath) {
    return [
        {
            label: "New File",
            action: () => createNewFile(folderPath)
        },
        {
            label: "New Folder",
            action: () => createNewFolder(folderPath)
        },
        { separator: true },
        {
            label: "Rename",
            action: () => renameFolder(folderPath)
        },
        {
            label: "Delete",
            danger: true,
            action: () => deleteFolder(folderPath)
        }
    ];
}

function getRootContextMenuItems() {
    return [
        {
            label: "New File",
            action: () => createNewFile("")
        },
        {
            label: "New Folder",
            action: () => createNewFolder("")
        }
    ];
}

function duplicateFile(filePath) {
    if (!Object.prototype.hasOwnProperty.call(files, filePath)) {
        return;
    }

    const parent = getParentPath(filePath);
    const extension = getExtension(filePath);
    const baseName = getBaseName(filePath);
    const nameWithoutExtension = extension
        ? baseName.slice(0, -extension.length)
        : baseName;

    let copyName = `${nameWithoutExtension} - copy${extension}`;
    let copyPath = parent ? `${parent}/${copyName}` : copyName;

    let number = 2;

    while (pathExists(copyPath)) {
        copyName = `${nameWithoutExtension} - copy ${number}${extension}`;
        copyPath = parent ? `${parent}/${copyName}` : copyName;
        number++;
    }

    saveFiles();

    files[copyPath] = files[filePath];

    saveFiles();
    renderFiles();
}

async function copyFilePath(filePath) {
    try {
        await navigator.clipboard.writeText(filePath);
    } catch (error) {
        const textarea = document.createElement("textarea");
        textarea.value = filePath;
        textarea.style.position = "fixed";
        textarea.style.opacity = "0";

        document.body.appendChild(textarea);
        textarea.select();

        const copied = document.execCommand("copy");
        textarea.remove();

        if (!copied) {
            alert("Could not copy file path.");
        }
    }
}

document.addEventListener("click", closeContextMenu);
document.addEventListener("contextmenu", event => {
    if (
        activeContextMenu &&
        !activeContextMenu.contains(event.target)
    ) {
        closeContextMenu();
    }
});

document.addEventListener("keydown", event => {
    if (event.key === "Escape") {
        closeContextMenu();
    }
});

window.addEventListener("resize", closeContextMenu);
window.addEventListener("scroll", closeContextMenu, true);

function renderFiles() {
    if (!fileList) return;

    fileList.innerHTML = "";

    const root = document.createElement("div");
    root.className = "studio-tree-root";

    const rootHeading = document.createElement("div");
    rootHeading.className = "studio-tree-root-heading";

    const rootName = document.createElement("strong");
    rootName.textContent = getActiveProject()?.name || "MY PROJECT";

    const rootActions = document.createElement("div");
    rootActions.className = "studio-tree-actions";

    rootActions.append(
        createActionButton("+F", "New file", () => createNewFile("")),
        createActionButton("+D", "New folder", () => createNewFolder(""))
    );

    root.addEventListener("contextmenu", event => {
    if (
        event.target === root ||
        event.target === rootHeading ||
        event.target === rootName
    ) {
        showContextMenu(event, getRootContextMenuItems());
    }
});

    rootHeading.append(rootName, rootActions);
    root.appendChild(rootHeading);

    renderFolderContents(root, "");

    fileList.appendChild(root);
}

function renderFolderContents(container, parentPath) {
    const childFolders = folders
        .filter(path => getParentPath(path) === parentPath)
        .sort((a, b) => a.localeCompare(b));

    const childFiles = Object.keys(files)
        .filter(path => getParentPath(path) === parentPath)
        .sort((a, b) => a.localeCompare(b));

    childFolders.forEach(folderPath => {
        const folderName = getBaseName(folderPath);

        const folder = document.createElement("div");
        folder.className = "studio-tree-folder";

        const heading = document.createElement("div");
        heading.className = "studio-tree-folder-heading";

        const toggle = document.createElement("button");
        toggle.type = "button";
        toggle.className = "studio-tree-folder-toggle";
        toggle.textContent = "▾";
        toggle.setAttribute("aria-label", "Toggle folder");

        const name = document.createElement("span");
        name.className = "studio-tree-folder-name";
        name.textContent = folderName;

        const icon = document.createElement("span");
        icon.className = "studio-tree-folder-icon";
        icon.textContent = "📁";

        heading.append(toggle, icon, name);

        const children = document.createElement("div");
        children.className = "studio-tree-children";

        function toggleFolder() {
            children.hidden = !children.hidden;
            toggle.textContent = children.hidden ? "▸" : "▾";
            heading.classList.toggle("selected", !children.hidden);
            selectedFolder = folderPath;
        }

        toggle.addEventListener("click", event => {
            event.stopPropagation();
            toggleFolder();
        });

        heading.addEventListener("click", toggleFolder);
        heading.addEventListener("contextmenu", event => {
    showContextMenu(
        event,
        getFolderContextMenuItems(folderPath)
    );
});

        const actions = document.createElement("div");
        actions.className = "studio-tree-actions";

        actions.append(
            createActionButton("+F", "New file in this folder", () => {
                createNewFile(folderPath);
            }),
            createActionButton("+D", "New subfolder", () => {
                createNewFolder(folderPath);
            }),
            createActionButton("✎", "Rename folder", () => {
                renameFolder(folderPath);
            }),
            createActionButton("×", "Delete folder", () => {
                deleteFolder(folderPath);
            })
        );

        heading.appendChild(actions);

        renderFolderContents(children, folderPath);

        folder.append(heading, children);
        container.appendChild(folder);
    });

    childFiles.forEach(filePath => {
        const button = document.createElement("button");

        button.type = "button";
        button.className = "studio-file";

        if (filePath === activeFile) {
            button.classList.add("active");
        }

        const name = document.createElement("span");
        name.className = "studio-tree-file-name";
        name.textContent = getBaseName(filePath);

        button.append(createFileIcon(filePath), name);

        button.addEventListener("click", () => openFile(filePath));

        button.addEventListener("contextmenu", event => {
    showContextMenu(
        event,
        getFileContextMenuItems(filePath)
    );
});

        container.appendChild(button);
    });
}


/* =========================================================
   FILE MANAGEMENT
========================================================= */

function isValidName(name) {
    return Boolean(
        name &&
        name.trim() &&
        !name.includes("/") &&
        !name.includes("\\") &&
        name !== "." &&
        name !== ".."
    );
}

function pathExists(path) {
    return (
        Object.prototype.hasOwnProperty.call(files, path) ||
        folders.includes(path)
    );
}

function createNewFile(parentPath) {
    const name = prompt("Enter file name:");

    if (!isValidName(name)) return;

    const path = parentPath
        ? `${parentPath}/${name.trim()}`
        : name.trim();

    if (pathExists(path)) {
        alert("A file or folder with this name already exists.");
        return;
    }
files[path] = "";

if (parentPath) selectedFolder = parentPath;

// Select the first HTML file automatically
if (
    !entryPoint &&
    [".html", ".htm"].includes(getExtension(path))
) {
    entryPoint = path;
}

renderEntryPointSelector();

saveFiles();
openFile(path);
}

function createNewFolder(parentPath) {
    const name = prompt("Enter folder name:");

    if (!isValidName(name)) return;

    const path = parentPath
        ? `${parentPath}/${name.trim()}`
        : name.trim();

    if (pathExists(path)) {
        alert("A file or folder with this name already exists.");
        return;
    }

    folders.push(path);
    selectedFolder = path;

    saveFiles();
    renderFiles();
}

function renameFile(oldPath) {
    const oldName = getBaseName(oldPath);
    const newName = prompt("Enter new file name:", oldName);

    if (!isValidName(newName)) return;

    const parent = getParentPath(oldPath);
    const newPath = parent
        ? `${parent}/${newName.trim()}`
        : newName.trim();

    if (newPath === oldPath) return;

    if (pathExists(newPath)) {
        alert("A file or folder with this name already exists.");
        return;
    }

    saveFiles();

    files[newPath] = files[oldPath];
    delete files[oldPath];
if (activeFile === oldPath) {
    activeFile = newPath;
}

if (entryPoint === oldPath) {
    entryPoint = newPath;
}

renderEntryPointSelector();
saveFiles();
renderFiles();
openFile(activeFile);
}

function renameFolder(oldPath) {
    const oldName = getBaseName(oldPath);
    const newName = prompt("Enter new folder name:", oldName);

    if (!isValidName(newName)) return;

    const parent = getParentPath(oldPath);
    const newPath = parent
        ? `${parent}/${newName.trim()}`
        : newName.trim();

    if (newPath === oldPath) return;

    if (
        pathExists(newPath) ||
        folders.some(path => path.startsWith(newPath + "/"))
    ) {
        alert("This folder name is already in use.");
        return;
    }

    saveFiles();

    const updatedFiles = {};

    Object.entries(files).forEach(([path, content]) => {
        updatedFiles[
            path === oldPath || path.startsWith(oldPath + "/")
                ? newPath + path.substring(oldPath.length)
                : path
        ] = content;
    });

    files = updatedFiles;

    folders = folders.map(path =>
        path === oldPath || path.startsWith(oldPath + "/")
            ? newPath + path.substring(oldPath.length)
            : path
    );

    if (activeFile === oldPath || activeFile.startsWith(oldPath + "/")) {
        activeFile = newPath + activeFile.substring(oldPath.length);
    }

    if (entryPoint === oldPath || entryPoint.startsWith(oldPath + "/")) {
    entryPoint = newPath + entryPoint.substring(oldPath.length);
}

renderEntryPointSelector();

    saveFiles();
    renderFiles();

    if (activeFile && files[activeFile] !== undefined) {
        openFile(activeFile);
    }
}

function deleteFile(path) {
    if (!confirm(`Delete ${getBaseName(path)}?`)) return;

    saveFiles();

    if (editorView && activeFile === path) {
        editorView.destroy();
        editorView = null;
    }
delete files[path];

if (activeFile === path) {
    activeFile = Object.keys(files)[0] || "";
}

if (entryPoint === path) {
    entryPoint = "";
}

renderEntryPointSelector();

    saveFiles();
    renderFiles();
    renderTab();

    if (activeFile) {
        createEditor(activeFile);
    } else {
        editorElement.innerHTML = "";
    }
}

function deleteFolder(path) {
    if (!confirm(`Delete folder ${getBaseName(path)} and all its contents?`)) {
        return;
    }

    saveFiles();

    const affectedFiles = Object.keys(files).filter(
        file => file.startsWith(path + "/")
    );

    if (affectedFiles.includes(activeFile) && editorView) {
        editorView.destroy();
        editorView = null;
    }

    affectedFiles.forEach(file => delete files[file]);
    if (entryPoint && affectedFiles.includes(entryPoint)) {
    entryPoint = "";
}

renderEntryPointSelector();

    folders = folders.filter(folder =>
        folder !== path && !folder.startsWith(path + "/")
    );

    if (activeFile === path || activeFile.startsWith(path + "/")) {
        activeFile = Object.keys(files)[0] || "";
    }

    saveFiles();
    renderFiles();
    renderTab();

    if (activeFile) {
        createEditor(activeFile);
    } else {
        editorElement.innerHTML = "";
    }
}


/* =========================================================
   EDITOR AND TABS
========================================================= */

function renderTab() {
    if (!tabsElement) return;

    tabsElement.innerHTML = "";

    if (!activeFile || files[activeFile] === undefined) {
        languageElement.textContent = "No file";
        return;
    }

    const tab = document.createElement("div");
    tab.className = "studio-tab active";

    const name = document.createElement("span");
    name.textContent = getBaseName(activeFile);

    tab.append(createFileIcon(activeFile), name);
    tabsElement.appendChild(tab);

    languageElement.textContent = getLanguageName(activeFile);
}


function htmlCompletionSource(context) {
    const match = context.matchBefore(/!?[a-zA-Z]*$/);

    if (!match) return null;

    if (match.from === match.to && !context.explicit) {
        return null;
    }

    const htmlTemplate = `<!DOCTYPE html>
<html lang="\${1:en}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>\${2:My Website}</title>
    <link rel="stylesheet" href="\${3:style.css}">
</head>
<body>
    \${4:<!-- Your content here -->}

    <script src="\${5:script.js}"></script>
</body>
</html>`;

    return {
        from: match.from,
        options: [
            {
                label: "html",
                detail: "HTML5 Document",
                info: "Create a complete HTML5 document",
                type: "keyword",
                apply: snippet(htmlTemplate)
            },
            {
                label: "!",
                detail: "HTML5 Boilerplate",
                info: "Generate the default HTML document",
                type: "keyword",
                apply: snippet(htmlTemplate)
            }
        ],
        validFor: /^!?[a-zA-Z]*$/
    };
}





function createEditor(filename) {
    if (!filename || files[filename] === undefined) return;

    const isLight = getCurrentTheme() === "light";

    const extensions = [
        abbreviationTracker({
            syntax: filename.endsWith(".css") ? "css" : "html"
        }),

        autocompletion({
            override: [
                context => {
                    if (
                        filename.endsWith(".html") ||
                        filename.endsWith(".htm")
                    ) {
                        return htmlCompletionSource(context);
                    }

                    return null;
                }
            ],
            activateOnTyping: true,
            defaultKeymap: true
        }),

        Prec.highest(
            keymap.of([
                {
                    key: "Tab",
                    run: view => {
                        if (acceptCompletion(view)) {
                            return true;
                        }

                        return expandAbbreviation(view);
                    }
                }
            ])
        ),

        lineNumbers(),
        highlightActiveLine(),
        history(),
        indentOnInput(),
        syntaxHighlighting(defaultHighlightStyle, { fallback: true }),
        keymap.of([...defaultKeymap, ...historyKeymap]),

        // Editor theme
        isLight ? lightEditorTheme : oneDark,

        EditorView.lineWrapping,

        EditorView.updateListener.of(update => {
            if (update.docChanged) {
                files[filename] = update.state.doc.toString();
                scheduleAutoSave();
            }
        }),

        EditorView.theme({
            "&": {
                height: "100%",
                fontSize: "14px",
                backgroundColor: isLight ? "#ffffff" : "#101116",
                color: isLight ? "#202637" : "#e8eaf2"
            },

            ".cm-scroller": {
                fontFamily: "Consolas, monospace",
                overflow: "auto"
            },

            ".cm-content": {
                padding: "10px 0"
            },

            ".cm-gutters": {
                backgroundColor: isLight ? "#f1f3f8" : "#101116",
                color: isLight ? "#778197" : "#9298aa",
                border: "none"
            },

            ".cm-activeLine": {
                backgroundColor: isLight ? "#f4f6fb" : "#1c1f29"
            },

            ".cm-activeLineGutter": {
                backgroundColor: isLight ? "#e8ebf3" : "#1c1f29"
            }
        })
    ];

    const language = getLanguageExtension(filename);

    if (language) {
        extensions.push(language());
    }

    const state = EditorState.create({
        doc: files[filename],
        extensions
    });

    if (editorView) {
        editorView.destroy();
    }

    editorElement.innerHTML = "";

    editorView = new EditorView({
        state,
        parent: editorElement
    });
}


function openFile(filename) {
    if (files[filename] === undefined) return;

    saveFiles();

    activeFile = filename;

    renderFiles();
    renderTab();
    createEditor(filename);

    saveFiles();
}


/* =========================================================
   PANELS
========================================================= */

function initializePanels() {
    const buttons = document.querySelectorAll(".panel-tab");
    const preview = document.getElementById("preview-panel");
    const consolePanel = document.getElementById("console-panel");

    buttons.forEach(button => {
        button.addEventListener("click", () => {
            buttons.forEach(item => item.classList.remove("active"));
            button.classList.add("active");

            const showPreview = button.dataset.panel === "preview";

            preview.hidden = !showPreview;
            consolePanel.hidden = showPreview;
        });
    });
}

function showConsoleMessage(type, message) {
    const consolePanel = document.getElementById("console-panel");

    if (!consolePanel) return;

    let output = consolePanel.querySelector(".console-output");

    if (!output) {
        consolePanel.innerHTML = "";

        output = document.createElement("div");
        output.className = "console-output";

        consolePanel.appendChild(output);
    }

    const line = document.createElement("div");

    line.className = `console-line console-${type}`;
    line.textContent = `[${type.toUpperCase()}] ${message}`;

    output.appendChild(line);
}

function resolveProjectFile(reference, htmlPath) {
    if (!reference || typeof reference !== "string") {
        return null;
    }

    const value = reference.trim();

    // External URLs and special resources
    if (
        /^(https?:)?\/\//i.test(value) ||
        /^(data:|blob:|javascript:|mailto:|tel:)/i.test(value) ||
        value.startsWith("#")
    ) {
        return null;
    }

    let cleanPath = value.split(/[?#]/)[0];

    try {
        cleanPath = decodeURIComponent(cleanPath);
    } catch {
        // Keep original path if decoding fails
    }

    const basePath = cleanPath.startsWith("/")
        ? ""
        : getParentPath(htmlPath);

    const combinedPath = basePath
        ? `${basePath}/${cleanPath}`
        : cleanPath.replace(/^\/+/, "");

    const parts = [];

    combinedPath.split("/").forEach(part => {
        if (!part || part === ".") return;

        if (part === "..") {
            parts.pop();
        } else {
            parts.push(part);
        }
    });

    const resolvedPath = parts.join("/");

    if (Object.prototype.hasOwnProperty.call(files, resolvedPath)) {
        return resolvedPath;
    }

    // Case-insensitive fallback
    return Object.keys(files).find(
        path => path.toLowerCase() === resolvedPath.toLowerCase()
    ) || null;
}
/* =========================================================
   FRONTEND PREVIEW
========================================================= */

function runPreview() {
    saveFiles();

    const preview = document.getElementById("preview-panel");

    if (!preview) return;

    // Use the selected HTML entry point
    let htmlPath = entryPoint;

    if (
        !htmlPath ||
        !Object.prototype.hasOwnProperty.call(files, htmlPath) ||
        ![".html", ".htm"].includes(getExtension(htmlPath))
    ) {
        renderEntryPointSelector();
        htmlPath = entryPoint;

        if (!entryPoint) {
            alert("This project does not contain an HTML file.");
            return;
        }
    }

    if (!htmlPath) {
        alert("This project does not contain an HTML file.");
        return;
    }

    const htmlCode = files[htmlPath] || "";

    // Parse HTML
    const parser = new DOMParser();

    const parsedDocument = parser.parseFromString(
        htmlCode,
        "text/html"
    );

    // Console bridge
    const bridge = `
(function () {
    const original = {
        log: console.log,
        warn: console.warn,
        error: console.error
    };

    ["log", "warn", "error"].forEach(function (type) {
        console[type] = function (...args) {
            parent.postMessage({
                source: "code-studio-console",
                type: type,
                message: args.map(value => {
                    try {
                        return typeof value === "object"
                            ? JSON.stringify(value)
                            : String(value);
                    } catch {
                        return String(value);
                    }
                }).join(" ")
            }, "*");

            original[type].apply(console, args);
        };
    });

    window.addEventListener("error", function (event) {
        parent.postMessage({
            source: "code-studio-console",
            type: "error",
            message: event.message
        }, "*");
    });
})();
`;

    // Insert console bridge before other scripts
    const bridgeScript = parsedDocument.createElement("script");
    bridgeScript.textContent = bridge;

    parsedDocument.head.prepend(bridgeScript);

    // Track CSS files already loaded
    const loadedStylesheets = new Set();

    // Resolve local CSS files
    const stylesheetLinks = Array.from(
        parsedDocument.querySelectorAll(
            'link[rel~="stylesheet"][href]'
        )
    );

    stylesheetLinks.forEach(link => {
        const href = link.getAttribute("href");

        const filePath = resolveProjectFile(
            href,
            htmlPath
        );

        if (!filePath) return;

        const cssCode = files[filePath];

        if (typeof cssCode !== "string") return;

        const style = parsedDocument.createElement("style");

        style.textContent = cssCode.replace(
            /<\/style/gi,
            "<\\/style"
        );

        link.replaceWith(style);

        loadedStylesheets.add(filePath);
    });

    // Apply currently active CSS file
    // This allows running CSS directly on the selected HTML page
    if (
        activeFile &&
        getExtension(activeFile) === ".css" &&
        typeof files[activeFile] === "string" &&
        !loadedStylesheets.has(activeFile)
    ) {
        const activeStyle = parsedDocument.createElement("style");

        activeStyle.setAttribute(
            "data-code-studio-active-css",
            activeFile
        );

        activeStyle.textContent = files[activeFile].replace(
            /<\/style/gi,
            "<\\/style"
        );

        // Append after existing styles so active CSS can override them
        parsedDocument.head.appendChild(activeStyle);
    }

    // Resolve local JavaScript files
    const scriptElements = Array.from(
        parsedDocument.querySelectorAll("script[src]")
    );

    scriptElements.forEach(script => {
        const src = script.getAttribute("src");

        const filePath = resolveProjectFile(
            src,
            htmlPath
        );

        if (!filePath) return;

        const jsCode = files[filePath];

        if (typeof jsCode !== "string") return;

        const newScript = parsedDocument.createElement("script");

        // Preserve script attributes except src
        Array.from(script.attributes).forEach(attribute => {
            if (attribute.name !== "src") {
                newScript.setAttribute(
                    attribute.name,
                    attribute.value
                );
            }
        });

        newScript.textContent = jsCode.replace(
            /<\/script/gi,
            "<\\/script"
        );

        script.replaceWith(newScript);
    });

    // Create preview iframe
    preview.innerHTML = "";

    const frame = document.createElement("iframe");

    frame.setAttribute("sandbox", "allow-scripts");
    frame.setAttribute("title", "Code Preview");

    frame.style.width = "100%";
    frame.style.height = "100%";
    frame.style.border = "0";

    frame.srcdoc =
        "<!DOCTYPE html>" +
        parsedDocument.documentElement.outerHTML;

    preview.appendChild(frame);

    // Reset console
    const consolePanel = document.getElementById("console-panel");

    if (consolePanel) {
        consolePanel.innerHTML = '<div class="console-output"></div>';
    }

    // Open preview panel
    document.querySelector('[data-panel="preview"]')?.click();
}

/* =========================================================
   PYTHON / PYODIDE
========================================================= */

function getPyodide() {
    if (pyodideInstance) {
        return Promise.resolve(pyodideInstance);
    }

    if (!pyodideLoading) {
        pyodideLoading = new Promise((resolve, reject) => {
            const script = document.createElement("script");

            script.src =
                "https://cdn.jsdelivr.net/pyodide/v0.29.0/full/pyodide.js";

            script.onload = async () => {
                try {
                    if (typeof window.loadPyodide !== "function") {
                        throw new Error("Pyodide failed to initialize.");
                    }

                    const instance = await window.loadPyodide({
                        indexURL:
                            "https://cdn.jsdelivr.net/pyodide/v0.29.0/full/"
                    });

                    pyodideInstance = instance;
                    resolve(instance);

                } catch (error) {
                    reject(error);
                }
            };

            script.onerror = () => {
                reject(new Error("Could not download Pyodide."));
            };

            document.head.appendChild(script);

        }).catch(error => {
            pyodideLoading = null;
            throw error;
        });
    }

    return pyodideLoading;
}

async function runPython() {
    saveFiles();

    const code = files[activeFile];

    if (code === undefined || !isPythonFile(activeFile)) return;

    const consolePanel = document.getElementById("console-panel");

    consolePanel.innerHTML = '<div class="console-output"></div>';

    document.querySelector('[data-panel="console"]').click();

    showConsoleMessage("info", `Running ${activeFile}...`);

    try {
        const pyodide = await getPyodide();

        pyodide.setStdout({
            batched: output => {
                showConsoleMessage("log", output);
            }
        });

        pyodide.setStderr({
            batched: output => {
                showConsoleMessage("error", output);
            }
        });

        await pyodide.runPythonAsync(code);

        showConsoleMessage("success", "Python execution completed.");

    } catch (error) {
        console.error("Python execution error:", error);
        showConsoleMessage("error", error.message);
    }
}


/* =========================================================
   INITIALIZATION
========================================================= */
function initialize() {
    initializeTheme();
    loadFiles();

    renderProjectSelector();
    renderFiles();
    renderTab();

    if (activeFile) {
        createEditor(activeFile);
    }

    initializePanels();
projectSelector?.addEventListener("change", event => {
    switchProject(event.target.value);
});

document.getElementById("entry-point-selector")
    ?.addEventListener("change", event => {
        entryPoint = event.target.value;
        saveFiles();
    });

    document.getElementById("new-project")?.addEventListener("click", createNewProject);
    document.getElementById("rename-project")?.addEventListener("click", renameProject);
    document.getElementById("delete-project")?.addEventListener("click", deleteProject);

    document.getElementById("run-code")?.addEventListener("click", () => {
        if (isPythonFile(activeFile)) {
            runPython();
        } else {
            runPreview();
        }
    });

    document.getElementById("save-project")?.addEventListener("click", () => {
        saveFiles();

        const button = document.getElementById("save-project");
        const oldText = button.textContent;

        button.textContent = "Saved";

        setTimeout(() => {
            button.textContent = oldText;
        }, 1500);
    });

    document.getElementById("toggle-sidebar")?.addEventListener("click", () => {
        document.getElementById("studio-sidebar")?.classList.toggle("collapsed");
    });

    window.addEventListener("beforeunload", saveFiles);
}

if (editorElement && fileList && tabsElement) {
    initialize();
}
