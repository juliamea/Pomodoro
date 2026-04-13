from tkinter import *
import os
import platform

# --- КОНСТАНТЫ ---
WORK_MIN = 25
BREAK_MIN = 5
LONG_BREAK_MIN = 15

# --- ПЕРЕМЕННЫЕ ---
current_time = WORK_MIN * 60
timer_id = None
work_sessions_completed = 0
current_session_type = "work"

# ФУНКЦИЯ ВОСПРОИЗВЕДЕНИЯ ЗВУКА
def play_sound():
    try:
        if platform.system() == "Windows":
            import winsound
            winsound.Beep(1000, 500)
        elif platform.system() == "Darwin":
            os.system('afplay /System/Library/Sounds/Glass.aiff')
        else:
            os.system('printf "\a"')
    except:
        pass

def format_time(seconds):
    minutes = seconds // 60
    secs = seconds % 60
    return f"{minutes:02d}:{secs:02d}"

def update_timer():
    #Обновляет таймер каждую секунду
    global current_time, is_running, timer_id
    if is_running and current_time > 0:
        current_time -= 1
        time_label.config(text=format_time(current_time))
        # Запланировать следующий вызов ТОЛЬКО если таймер всё ещё работает
        if is_running:
            timer_id = root.after(1000, update_timer)

    elif current_time == 0 and is_running:
        # Время вышло — завершаем сессию
        finish_current_session()

def finish_current_session():
    global is_running, work_sessions_completed, current_session_type, current_time, timer_id

    is_running = False

    if timer_id:
        root.after_cancel(timer_id)
        timer_id = None

    play_sound()

    # Увеличиваем счётчик ТОЛЬКО для рабочих сессий
    if current_session_type == "work":
        work_sessions_completed += 1
        status_label.config(text="Работа завершена! Отдыхаем...")
        title_label.config(text="Отдых")

        # Определяем, какой перерыв нужен
        if work_sessions_completed % 4 == 0:
            current_time = LONG_BREAK_MIN * 60
            current_session_type = "long_break"
            time_label.config(text=format_time(current_time))
            status_label.config(text="Перерыв 15 минут!")
            title_label.config(text="Длинный перерыв")
        else:
            current_time = BREAK_MIN * 60
            current_session_type = "short_break"
            time_label.config(text=format_time(current_time))
            status_label.config(text="Перерыв 5 минут")
            title_label.config(text="Короткий перерыв")

        # Автоматически запускаем перерыв
        is_running = True
        timer_id = root.after(1000, update_timer)

    else:  # закончился перерыв
        status_label.config(text="Перерыв закончен! Начинаем работу!")
        current_time = WORK_MIN * 60
        current_session_type = "work"
        time_label.config(text=format_time(current_time))
        title_label.config(text=f"Помидорка № {work_sessions_completed + 1}")
        status_label.config(text="Выжимаем помидор...")

        is_running = True
        timer_id = root.after(1000, update_timer)

def start_work():
    global current_time, is_running, current_session_type, timer_id

    # Полная остановка текущего таймера
    stop_timer()

    current_session_type = "work"
    current_time = WORK_MIN * 60
    time_label.config(text=format_time(current_time))
    status_label.config(text="Выжимаем помидор...")
    title_label.config(text=f"Помидорка № {work_sessions_completed + 1}")

    is_running = True
    update_timer()

def start_break():
    global current_time, is_running, current_session_type, timer_id

    stop_timer()

    current_session_type = "short_break"
    current_time = BREAK_MIN * 60
    time_label.config(text=format_time(current_time))
    status_label.config(text="Перерыв 5 минут")
    title_label.config(text="Короткий перерыв")

    is_running = True
    update_timer()

def start_long_break():
    global current_time, is_running, current_session_type, timer_id

    stop_timer()

    current_session_type = "long_break"
    current_time = LONG_BREAK_MIN * 60
    time_label.config(text=format_time(current_time))
    status_label.config(text="Перерыв 15 минут!")
    title_label.config(text="Длинный перерыв")

    is_running = True
    update_timer()

def pause_timer():
    """Пауза"""
    global is_running
    is_running = False
    status_label.config(text="На паузе")

def resume_timer():
    """Продолжить таймер"""
    global is_running
    if not is_running and current_time > 0:
        is_running = True
        if current_session_type == "work":
            status_label.config(text="Продолжаем работу...")
        else:
            status_label.config(text="Отдых...")
        update_timer()  # Запускаем заново

def stop_timer():
    global is_running, timer_id
    is_running = False

    # ОТМЕНЯЕМ все запланированные вызовы
    if timer_id:
        root.after_cancel(timer_id)
        timer_id = None

def reset_timer():
    global current_time, is_running, work_sessions_completed, timer_id, current_session_type

    stop_timer()

    work_sessions_completed = 0
    current_session_type = "work"
    current_time = WORK_MIN * 60
    time_label.config(text=format_time(current_time))
    status_label.config(text="Готов к работе!")
    title_label.config(text="Помидорка #1")

# --- СОЗДАНИЕ ИНТЕРФЕЙСА ---
root = Tk()
root.title("🍅 Pomodoro Timer")
root.geometry("550x450")
root.configure(bg="#f29191")
root.resizable(False, False)

# Заголовок
title_label = Label(
    root,
    text="Помидорка #1",
    font=("Courier", 20, "bold"),
    bg="#f29191",
    fg="white"
)
title_label.pack(pady=(10, 20), padx=10, fill="x", anchor="center")

# Таймер
time_label = Label(
    root,
    text=format_time(WORK_MIN * 60),
    font=("Courier", 64, "bold"),
    bg="#f29191",
    fg="white"
)
time_label.pack()

# Статус
status_label = Label(
    root,
    text="Жми НАЧАТЬ РАБОТУ",
    font=("Courier", 16, "bold"),
    bg="#f29191",
    fg="white"
)
status_label.pack(pady=20, anchor="center")

# Первый ряд кнопок
button_frame = Frame(root, bg="#f29191")
button_frame.pack(pady=20)

work_btn = Button(
    button_frame,
    text="НАЧАТЬ РАБОТУ",
    font=("Courier", 12, "bold"),
    bg="#4ECDC4",
    fg="black",
    padx=15,
    pady=8,
    width=14,
    command=start_work
)
work_btn.grid(row=0, column=0, padx=5)

break_btn = Button(
    button_frame,
    text="ПЕРЕРЫВ 5 МИН.",
    font=("Courier", 12, "bold"),
    bg="#4ECDC4",
    fg="black",
    padx=15,
    pady=8,
    width=14,
    command=start_break
)
break_btn.grid(row=0, column=1, padx=5)

long_break_btn = Button(
    button_frame,
    text="ДЛИННЫЙ ПЕРЕРЫВ",
    font=("Courier", 12, "bold"),
    bg="#4ECDC4",
    fg="black",
    padx=15,
    pady=8,
    width=14,
    command=start_long_break
)
long_break_btn.grid(row=0, column=2, padx=5)

# Второй ряд кнопок
control_frame = Frame(root, bg="#f29191")
control_frame.pack(pady=(5, 20))

pause_btn = Button(
    control_frame,
    text="ПАУЗА",
    font=("Courier", 12, "bold"),
    bg="#FFE66D",
    fg="black",
    padx=20,
    pady=8,
    width=10,
    command=pause_timer
)
pause_btn.grid(row=0, column=0, padx=5)

resume_btn = Button(
    control_frame,
    text="ПРОДОЛЖИТЬ",
    font=("Courier", 12, "bold"),
    bg="#FFE66D",
    fg="black",
    padx=20,
    pady=8,
    width=10,
    command=resume_timer
)
resume_btn.grid(row=0, column=1, padx=5)

reset_btn = Button(
    control_frame,
    text="СБРОС",
    font=("Courier", 12, "bold"),
    bg="#FF6B6B",
    fg="black",
    padx=20,
    pady=8,
    width=10,
    command=reset_timer
)
reset_btn.grid(row=0, column=2, padx=5)

# Информационная панель
info_frame = Frame(root, bg="#ee8686", bd=0)
info_frame.pack(pady=(10, 10), padx=10)

info_label = Label(
    info_frame,
    text="Как работает приложение:\n\n"
         "25 мин работы → 5 мин. отдыха\n"
         "Каждые 4 помидорки → 15 мин. отдыха\n"
         "Считаются только рабочие сессии\n",
    font=("Courier", 11),
    bg="#f29191",
    fg="white",
    padx=30,
    pady=20,
    justify="left"
)
info_label.pack()

# --- ЗАПУСК ---
root.mainloop()