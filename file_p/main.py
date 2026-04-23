# def sum(a, b):
#     print(a + b)
#
# def multiply(a,b):
#     return a * b
#
# sum(10,10)
#
# print(multiply(20,10))
# a = multiply(5,5)
# print(a)
#
# a += 5
# print(a)
#


class Animal:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def make_sound(self):
        print("Meow")

    def info(self):
        return f"Имя: {self.name}, Возраст: {self.age} лет"

# animal = Animal("Неизвестное", 5)
# print(animal.info())
# animal.make_sound()


class Cat(Animal):
    pass

cat = Cat("Busya", 14)
print(cat.info())
cat.make_sound()


'''
Задание:
Создай базовый класс Person, который будет представлять человека.
 Затем создай несколько подклассов, представляющих разные профессии 
 (например, Doctor, Teacher, Engineer).

Требования:
Класс Person должен содержать:

Атрибуты: name (имя) и age (возраст).
Метод introduce(), который выводит фразу вида:
"Меня зовут [имя], мне [возраст] лет."
Каждая профессия (подкласс) должна:

Наследоваться от Person.
Переопределять метод introduce(), добавляя информацию о профессии. Например:
"Меня зовут Анна, мне 30 лет. Я работаю врачом."
Создай несколько объектов разных профессий и вызови метод introduce() для каждого.
'''