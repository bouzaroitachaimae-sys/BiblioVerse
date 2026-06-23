from django.core.management.base import BaseCommand
from django.utils.text import slugify
from accounts.models import User, Notification
from books.models import Category, Book

CATEGORIES = [
    ("Classiques",      "Cl"), ("Roman",           "Ro"),
    ("Science-Fiction", "SF"), ("Dystopie",        "Dy"),
    ("Fantastique",     "Fa"), ("Essai",           "Es"),
    ("Développement",   "Dv"),
]

BOOKS = [
    ("Le Petit Prince",          "Antoine de Saint-Exupéry", "Classiques",      1.5, True,  True,  "Un conte poétique et philosophique qui touche tous les coeurs.", 96),
    ("L'Alchimiste",             "Paulo Coelho",             "Roman",            2.0, True,  False, "Le voyage initiatique d'un berger andalou vers son destin.",    256),
    ("Dune",                     "Frank Herbert",            "Science-Fiction",  2.5, False, True,  "La saga d'une planète désertique et de celui qui la sauvera.", 688),
    ("1984",                     "George Orwell",            "Dystopie",         1.5, True,  True,  "Un roman visionnaire sur la surveillance totale et la tyrannie.", 368),
    ("Fondation",                "Isaac Asimov",             "Science-Fiction",  2.0, True,  False, "La chute d'un empire galactique et la naissance d'une nouvelle civilisation.", 296),
    ("Sapiens",                  "Yuval Noah Harari",        "Essai",            2.5, True,  True,  "Une brève histoire de l'humanité, des origines à nos jours.", 512),
    ("Les Misérables",           "Victor Hugo",              "Classiques",       2.0, True,  False, "L'épopée de Jean Valjean dans la France du XIXe siècle.", 1664),
    ("Harry Potter I",           "J.K. Rowling",             "Fantastique",      1.5, True,  True,  "Les aventures du jeune sorcier Harry Potter à Poudlard.", 320),
    ("Le Comte de Monte-Cristo", "Alexandre Dumas",          "Classiques",       2.5, False, False, "Vengeance, trahison et rédemption dans la France romantique.", 1244),
    ("Atomic Habits",            "James Clear",              "Développement",    2.0, True,  False, "Comment construire de bonnes habitudes.", 320),
    ("Neuromancien",             "William Gibson",           "Science-Fiction",  2.0, True,  False, "Le roman fondateur du cyberpunk.", 328),
    ("L'Étranger",               "Albert Camus",             "Classiques",       1.5, True,  True,  "Meursault et l'absurde — un chef-d'oeuvre.", 184),
]


class Command(BaseCommand):
    help = 'Seed the database with demo data'

    def handle(self, *args, **options):
        cats = {}
        for name, icon in CATEGORIES:
            cat, _ = Category.objects.get_or_create(
                slug=slugify(name),
                defaults={'name': name, 'icon': icon},
            )
            cats[name] = cat
            self.stdout.write(f'  Catégorie : {name}')

        for title, author, cat_name, price, avail, featured, desc, pages in BOOKS:
            Book.objects.get_or_create(
                title=title,
                defaults={
                    'author': author, 'category': cats[cat_name],
                    'price_per_day': price, 'is_available': avail,
                    'is_featured': featured, 'description': desc,
                    'language': 'Français', 'pages': pages,
                },
            )
            self.stdout.write(f'  Livre : {title}')

        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser(
                username='admin', email='admin@biblioverse.ma',
                password='admin123', first_name='Admin', last_name='BiblioVerse',
            )
            admin.role = 'admin'
            admin.save()
            self.stdout.write('  Admin : admin / admin123')

        if not User.objects.filter(username='marie').exists():
            user = User.objects.create_user(
                username='marie', email='marie@example.com',
                password='user123', first_name='Marie', last_name='Dupont',
            )
            Notification.objects.create(
                user=user,
                message='Bienvenue sur BiblioVerse ! Explorez notre catalogue.',
                notif_type='success',
            )
            self.stdout.write('  Utilisateur : marie / user123')

        self.stdout.write(self.style.SUCCESS('\nBase peuplée avec succes !'))
