#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'IMDC.settings')
django.setup()

from catalog.models import Category, Department, Product
from django.utils.text import slugify

# Add more categories
categories = [
    'Notebooks',
    'Pens & Pencils',
    'Paper & Pads',
    'Art Supplies',
    'Markers & Highlighters',
    'Folders & Binders',
    'Office Equipment',
]

print("Adding categories...")
for cat_name in categories:
    cat, created = Category.objects.get_or_create(
        name=cat_name,
        defaults={'slug': slugify(cat_name)}
    )
    if created:
        print(f"  ✓ Created: {cat_name}")
    else:
        print(f"  - Already exists: {cat_name}")

# Add more departments
departments = [
    'Engineering',
    'Medical',
    'Science',
    'Computer Science',
    'Business',
    'Liberal Arts',
    'Education',
]

print("\nAdding departments...")
for dept_name in departments:
    dept, created = Department.objects.get_or_create(
        name=dept_name,
        defaults={'slug': slugify(dept_name)}
    )
    if created:
        print(f"  ✓ Created: {dept_name}")
    else:
        print(f"  - Already exists: {dept_name}")

# Add more sample products
print("\nAdding sample products...")
products_data = [
    {
        'name': 'Engineering Notebook',
        'description': 'Standard engineering notebook with grid pages',
        'price': 85.00,
        'stock': 50,
        'category': 'Notebooks',
        'department': 'Engineering',
    },
    {
        'name': 'Lab Work Notebook - Medical',
        'description': 'Medical department lab notebook',
        'price': 95.00,
        'stock': 30,
        'category': 'Notebooks',
        'department': 'Medical',
    },
    {
        'name': 'Lab Work Notebook - Chemistry',
        'description': 'Chemistry lab notebook with safety guidelines',
        'price': 90.00,
        'stock': 25,
        'category': 'Notebooks',
        'department': 'Science',
    },
    {
        'name': 'Ballpoint Pen Set',
        'description': 'Pack of 10 quality ballpoint pens',
        'price': 45.00,
        'stock': 100,
        'category': 'Pens & Pencils',
        'department': 'Business',
    },
    {
        'name': 'Mechanical Pencil',
        'description': 'Professional mechanical pencil 0.5mm',
        'price': 35.00,
        'stock': 75,
        'category': 'Pens & Pencils',
        'department': 'Engineering',
    },
    {
        'name': 'Colored Markers Set',
        'description': 'Set of 24 vibrant colored markers',
        'price': 120.00,
        'stock': 40,
        'category': 'Markers & Highlighters',
        'department': 'Liberal Arts',
    },
    {
        'name': 'Highlighter Pack',
        'description': 'Pack of 5 fluorescent highlighters',
        'price': 55.00,
        'stock': 60,
        'category': 'Markers & Highlighters',
        'department': 'Liberal Arts',
    },
    {
        'name': 'Legal Pad',
        'description': 'Yellow legal pad 50 sheets',
        'price': 28.00,
        'stock': 120,
        'category': 'Paper & Pads',
        'department': 'Business',
    },
    {
        'name': 'Sketch Pad',
        'description': 'Premium sketch pad for artists 150gsm',
        'price': 65.00,
        'stock': 35,
        'category': 'Art Supplies',
        'department': 'Liberal Arts',
    },
    {
        'name': 'File Folder Set',
        'description': 'Set of 10 colorful file folders',
        'price': 42.00,
        'stock': 80,
        'category': 'Folders & Binders',
        'department': 'Education',
    },
]

for product_data in products_data:
    category = Category.objects.get(name=product_data['category'])
    department = Department.objects.get(name=product_data['department'])
    
    product, created = Product.objects.get_or_create(
        name=product_data['name'],
        defaults={
            'description': product_data['description'],
            'price': product_data['price'],
            'stock': product_data['stock'],
            'is_active': True,
            'category': category,
            'department': department,
        }
    )
    if created:
        print(f"  ✓ Created: {product_data['name']}")
    else:
        print(f"  - Already exists: {product_data['name']}")

print("\n✅ Data population complete!")
print(f"\nTotal Categories: {Category.objects.count()}")
print(f"Total Departments: {Department.objects.count()}")
print(f"Total Products: {Product.objects.count()}")
