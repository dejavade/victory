# import smtplib
# from email.mime.text import MIMEText
# from email.mime.multipart import MIMEMultipart

# # Твои данные для отправки
# sender_email = "deniss26038@gmail.com"
# receiver_email = "denplegssimo@mail.ru"
# password = "ibwq xncg azga lywq"  # Пароль приложения, если включена двухфакторная аутентификация

# # Настройки SMTP сервера Gmail
# smtp_server = "smtp.gmail.com"
# smtp_port = 587

# # Тема и содержимое письма
# subject = "Приweweвет!"
# body = "Привет!"

# # Создаем MIME сообщение
# message = MIMEMultipart()
# message["From"] = sender_email
# message["To"] = receiver_email
# message["Subject"] = subject

# # Прикрепляем тело письма
# message.attach(MIMEText(body, "plain"))

# # Отправка письма
# try:
#     with smtplib.SMTP(smtp_server, smtp_port) as server:
#         server.starttls()  # Защищенное соединение
#         server.login(sender_email, password)  # Логинимся в аккаунт
#         server.sendmail(sender_email, receiver_email, message.as_string())  # Отправляем письмо
#         print("Письмо успешно отправлено!")
# except Exception as e:
#     print(f"Ошибка при отправке письма: {e}")

