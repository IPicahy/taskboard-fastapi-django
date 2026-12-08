from argon2 import PasswordHasher

ph = PasswordHasher()
real_password = "test"  # Это ваш реальный пароль
hashed_password = ph.hash(real_password)
print("Хеш пароля:", hashed_password,"Реальный пароль",real_password)