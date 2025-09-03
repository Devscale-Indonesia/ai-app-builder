document.addEventListener('DOMContentLoaded', () => {
    const commandInput = document.getElementById('command-input');
    const output = document.getElementById('output');
    let tasks = [];

    const printToTerminal = (text) => {
        output.innerHTML += `<div>${text}</div>`;
        output.scrollTop = output.scrollHeight;
    };

    const handleCommand = (command) => {
        const [cmd, ...args] = command.split(' ');
        printToTerminal(`> ${command}`);

        switch (cmd) {
            case 'ls':
            case 'list':
                if (tasks.length === 0) {
                    printToTerminal('No tasks.');
                } else {
                    tasks.forEach((task, index) => {
                        printToTerminal(`${index + 1}. [${task.completed ? 'x' : ' '}] ${task.name}`);
                    });
                }
                break;
            case 'add':
                const taskName = args.join(' ');
                if (taskName) {
                    tasks.push({ name: taskName, completed: false });
                    printToTerminal(`Added: ${taskName}`);
                } else {
                    printToTerminal('Usage: add <task name>');
                }
                break;
            case 'complete':
                const taskIndex = parseInt(args[0], 10) - 1;
                if (!isNaN(taskIndex) && tasks[taskIndex]) {
                    tasks[taskIndex].completed = true;
                    printToTerminal(`Completed: ${tasks[taskIndex].name}`);
                } else {
                    printToTerminal('Invalid task number.');
                }
                break;
            case 'delete':
                const delIndex = parseInt(args[0], 10) - 1;
                if (!isNaN(delIndex) && tasks[delIndex]) {
                    const deletedTask = tasks.splice(delIndex, 1);
                    printToTerminal(`Deleted: ${deletedTask[0].name}`);
                } else {
                    printToTerminal('Invalid task number.');
                }
                break;
            case 'help':
                printToTerminal('Available commands: ls/list, add <task>, complete <task_number>, delete <task_number>');
                break;
            default:
                printToTerminal(`Command not found: ${cmd}. Type 'help' for a list of commands.`);
        }
    };

    commandInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            const command = commandInput.value.trim();
            if (command) {
                handleCommand(command);
            }
            commandInput.value = '';
        }
    });

    printToTerminal('Terminal To-Do. Type `help` for commands.');
});
