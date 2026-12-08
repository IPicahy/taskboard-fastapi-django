from django import forms

class TaskForm(forms.Form):
    title = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название задачи'})
    )
    description = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Описание'})
    )
    status = forms.ChoiceField(
        choices=[
            ('новая', 'Новая'),
            ('в процессе', 'В процессе'),
            ('на проверке', 'На проверке'),
            ('завершена', 'Завершена'),
            ('просрочена', 'Просрочена'),
        ],
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    priority = forms.ChoiceField(
        choices=[
            ('низкая', 'Низкая'),
            ('средняя', 'Средняя'),
            ('высокая', 'Высокая'),
            ('критическая', 'Критическая'),
        ],
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    deadline = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    department_id = forms.IntegerField(
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 1})
    )

class TaskFilterForm(forms.Form):
    status_filter = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Фильтр по статусу'})
    )
    priority = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Фильтр по приоритету'})
    )
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Поиск по названию'})
    )
