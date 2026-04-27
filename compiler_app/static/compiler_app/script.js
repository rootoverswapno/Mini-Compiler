document.addEventListener('DOMContentLoaded', () => {
    const compileBtn = document.getElementById('compile-btn');
    const clearBtn = document.getElementById('clear-btn');
    const sourceEditor = document.getElementById('source-code');
    const exampleSelect = document.getElementById('example-select');
    const errorContainer = document.getElementById('error-container');
    const errorList = document.getElementById('error-list');

    const examples = {
        arithmetic: `#include <stdio.h>\n\nint factorial(int n) {\n    if (n <= 1) {\n        return 1;\n    }\n    return n * factorial(n - 1);\n}\n\nint main() {\n    int num;\n    int result;\n    num = 5;\n    result = factorial(num);\n    print(result);\n    return 0;\n}`,
        ifelse: `int a;\nint b;\na = 10;\nb = 20;\n\nif (a < b) {\n    print(a);\n} else {\n    print(b);\n}`,
        while: `int i;\ni = 0;\n\nwhile (i < 5) {\n    print(i);\n    i = i + 1;\n}`,
        invalid: `int a;\nb = 10;\nprint(b);`
    };

    exampleSelect.addEventListener('change', (e) => {
        if (e.target.value) {
            sourceEditor.value = examples[e.target.value];
        }
    });

    clearBtn.addEventListener('click', () => {
        sourceEditor.value = '';
        resetVisualization();
    });

    compileBtn.addEventListener('click', async () => {
        const sourceCode = sourceEditor.value;
        if (!sourceCode.trim()) return;

        resetVisualization();
        compileBtn.disabled = true;
        compileBtn.innerText = 'Compiling...';

        try {
            const response = await fetch('/compile/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ source_code: sourceCode })
            });

            const data = await response.json();
            updateVisualization(data);
        } catch (error) {
            console.error('Error:', error);
            showGeneralError('Failed to connect to the server.');
        } finally {
            compileBtn.disabled = false;
            compileBtn.innerText = 'Compile & Visualize';
        }
    });

    function resetVisualization() {
        errorContainer.classList.add('hidden');
        errorList.innerHTML = '';
        
        document.querySelectorAll('.result-card').forEach(card => {
            card.className = 'card result-card';
            card.querySelector('.status-badge').innerText = 'Pending';
        });

        document.querySelectorAll('.pipeline-step').forEach(step => {
            step.className = 'pipeline-step';
        });

        document.querySelector('#tokens-table tbody').innerHTML = '';
        document.querySelector('#ast-output').innerText = '';
        document.querySelector('#symbols-table tbody').innerHTML = '';
        document.querySelector('#tac-table tbody').innerHTML = '';
        document.querySelector('#optimized-tac-table tbody').innerHTML = '';
        document.querySelector('#assembly-output').innerText = '';
    }

    function updateVisualization(data) {
        const { success, phases, errors, failed_phase } = data;

        // Update Pipeline and Cards status
        Object.keys(phases).forEach(phase => {
            const card = document.getElementById(`${phase}-card`);
            const step = document.querySelector(`.pipeline-step[data-phase="${phase}"]`);
            
            if (phases[phase].status === 'passed') {
                card.classList.add('passed');
                card.querySelector('.status-badge').innerText = 'Passed';
                step.classList.add('active-passed');
            }
        });

        if (!success) {
            const card = document.getElementById(`${failed_phase}-card`);
            const step = document.querySelector(`.pipeline-step[data-phase="${failed_phase}"]`);
            if (card) {
                card.classList.add('failed');
                card.querySelector('.status-badge').innerText = 'Failed';
            }
            if (step) step.classList.add('active-failed');
            showErrors(errors);
        }

        // Fill Data
        if (phases.lexical) fillTokens(phases.lexical.tokens);
        if (phases.syntax) fillAST(phases.syntax.ast);
        if (phases.semantic) fillSymbols(phases.semantic.symbol_table);
        if (phases.intermediate) fillTAC('tac-table', phases.intermediate.tac);
        if (phases.optimization) fillTAC('optimized-tac-table', phases.optimization.optimized_tac);
        if (phases.code_generation) fillAssembly(phases.code_generation.assembly);
    }

    function fillTokens(tokens) {
        const tbody = document.querySelector('#tokens-table tbody');
        tbody.innerHTML = tokens.map(t => `
            <tr>
                <td>${t.type}</td>
                <td><code>${t.value}</code></td>
                <td>${t.line}</td>
                <td>${t.column}</td>
            </tr>
        `).join('');
    }

    function fillAST(ast) {
        document.querySelector('#ast-output').innerText = JSON.stringify(ast, null, 2);
    }

    function fillSymbols(symbols) {
        const tbody = document.querySelector('#symbols-table tbody');
        tbody.innerHTML = symbols.map(s => `
            <tr>
                <td>${s.name}</td>
                <td>${s.type}</td>
                <td>${s.line}</td>
            </tr>
        `).join('');
    }

    function fillTAC(tableId, tac) {
        const tbody = document.querySelector(`#${tableId} tbody`);
        tbody.innerHTML = tac.map(instr => `
            <tr>
                <td>${instr.op}</td>
                <td>${instr.arg1 || '-'}</td>
                <td>${instr.arg2 || '-'}</td>
                <td>${instr.result || '-'}</td>
            </tr>
        `).join('');
    }

    function fillAssembly(assembly) {
        document.querySelector('#assembly-output').innerText = assembly.join('\n');
    }

    function showErrors(errors) {
        errorContainer.classList.remove('hidden');
        errorList.innerHTML = errors.map(err => `
            <li>
                <strong>Phase:</strong> ${err.phase || 'N/A'} | 
                <strong>Line:</strong> ${err.line || '?'}, <strong>Col:</strong> ${err.column || '?'} | 
                <span>${err.message}</span>
            </li>
        `).join('');
    }

    function showGeneralError(msg) {
        errorContainer.classList.remove('hidden');
        errorList.innerHTML = `<li>${msg}</li>`;
    }
});
