import questionary
import rich
import tinydb
import typer
import rich.console
import rich.table

def menu_principal():
    menup = questionary.select(
        'Escolha uma opção:',
        choices=[
            '1) Criar nova tarefa',
            '2) Acessar histórico de tarefas',
            '3) Excluir tarefa'
        ],
        instruction='(Use as setas)'
    ).ask()
    return menup

def criar_tarefa():
    titulo = questionary.text('Digite o título da tarefa:').ask()
    descricao = ''
    yndescricao = questionary.select(
        'Deseja adicionar uma descrição?',
        choices=[
            'Sim',
            'Não'
        ],
        instruction='(Use as setas)'
    ).ask()

    if yndescricao == 'Sim':
        descricao = questionary.text('Digite a descrição da tarefa:').ask()

    estilo = questionary.Style([
        ('concluida', 'fg:green bold'),
        ('pendente', 'fg:blue bold'),
        ('cancelada', 'fg:red bold')
    ])

    choices = [
        questionary.Choice(title=[('class:concluida', '✅ Concluída')], value='✅ Concluída'),
        questionary.Choice(title=[('class:pendente', '⏳ Pendente')], value='⏳ Pendente'),
        questionary.Choice(title=[('class:cancelada', '❌ Cancelada')], value='❌ Cancelada')
    ]

    status = questionary.select(
        'Qual é o status da tarefa?',
        choices=choices,
        instruction='(Use as setas)',
        style=estilo
    ).ask()

    tarefa_info = {
        'Título': titulo,
        'Descrição': descricao,
        'Status': status
    }

    return tarefa_info

def listar_tarefa(database=None):
    tarefas = database.all()

    if not tarefas:
        console.print('[yellow]O banco de dados está vazio.[/yellow]\n')
        return
    else:
        # Criando a tabela
        table = rich.table.Table(title='\nTarefas\n', show_lines=True)

        table.add_column('Título', justify='center')
        table.add_column('Descrição', justify='center', style='yellow')
        table.add_column('Status', justify='center')

        for item in tarefas:
            status = item.get('Status', '')

            if status == '✅ Concluída':
                cor_status = 'green'
            elif status == '⏳ Pendente':
                cor_status = 'blue'
            else:
                cor_status = 'red'

            table.add_row(
                item.get('Título'),
                item.get('Descrição'),
                f'[{cor_status}]{status}[/{cor_status}]'
            )

        console.print(table)
        print()

def excluir_tarefa(database=None):
    tarefas = database.all()

    if not tarefas:
        console.print('Não há tarefas para excluir!\n')
        return

    opcoes = [
        questionary.Choice(
            title=item.get('Título'),
            value=item.doc_id
        )
        for item in tarefas
    ]
    opcoes.append(questionary.Choice(title='↩️ Voltar', value='voltar'))

    deletar = questionary.select(
        'Selecione qual deseja excluir:',
        choices=opcoes,
        instruction='(Use as setas)'
    ).ask()

    if deletar == 'voltar':
        return

    db.remove(doc_ids=[deletar])
    console.print('[bold red]Tarefa removida com sucesso![/bold red]')



print('Lista de Tarefas\n')

app = typer.Typer()
db = tinydb.TinyDB('db.json')
console = rich.console.Console()

while True:
    menu = menu_principal()

    match menu:
        case '1) Criar nova tarefa':
            nova_tarefa = criar_tarefa()
            db.insert(nova_tarefa)
            rich.print(f'[bold green]Nova tarefa: {nova_tarefa['Título']} adicionada![/bold green]\n')

        case '2) Acessar histórico de tarefas':
            listar_tarefa(db)

        case '3) Excluir tarefa':
            excluir_tarefa(db)
