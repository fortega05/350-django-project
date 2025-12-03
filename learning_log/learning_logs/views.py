from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.utils import timezone # Needed for setting date_added on hardcoded data

from .models import Topic, Entry
from .forms import TopicForm, EntryForm

# --- Hardcoded Recipe Data for Initial Seeding ---
# This dictionary contains the categories and recipes requested by the user.
INITIAL_RECIPES = {
    "Entree": {
        "Ham Recipe": """
Ham Recipe
Ingredients:
- 1 Bone-in Ham (7-10 lbs)
- 1/2 cup brown sugar
- 1/4 cup honey
- 1/4 cup water

Steps:
1. Preheat oven to 325°F (160°C).
2. Score the surface of the ham in a diamond pattern.
3. In a small bowl, mix brown sugar, honey, and water for the glaze.
4. Place the ham in a roasting pan and brush half the glaze over the ham.
5. Bake for 15 minutes per pound, basting with the remaining glaze every 20 minutes.
6. Remove from oven and let rest for 10 minutes before slicing.
        """,
        "Turkey Recipe": """
Turkey Recipe
Ingredients:
- 1 whole Turkey (12-14 lbs), giblets removed
- 1/2 cup melted butter
- 1 tsp salt, 1/2 tsp pepper
- 1/2 cup chicken broth

Steps:
1. Preheat oven to 325°F (160°C).
2. Pat the turkey dry with paper towels. Rub the outside with melted butter, salt, and pepper.
3. Pour the chicken broth into the bottom of the roasting pan.
4. Roast for 3-4 hours, or until a meat thermometer reads 165°F (74°C) in the thigh. Baste occasionally.
5. Let rest for 20 minutes before carving.
        """,
    },
    "Appetizer": {
        "Mashed Potatoes Recipe": """
Mashed Potatoes Recipe
Ingredients:
- 5 lbs Russet Potatoes, peeled and quartered
- 1 cup Milk, warmed
- 1/2 cup Butter
- Salt and Pepper to taste

Steps:
1. Place potatoes in a large pot and cover with cold, salted water. Bring to a boil.
2. Cook until potatoes are easily pierced with a fork (about 15-20 minutes).
3. Drain the potatoes well and return them to the pot.
4. Add butter and mash until smooth.
5. Gradually stir in the warm milk until desired consistency is reached.
6. Season generously with salt and pepper.
        """,
        "Mac & Cheese Recipe": """
Mac & Cheese Recipe
Ingredients:
- 1 lb Elbow Macaroni
- 4 Tbsp Butter
- 4 Tbsp Flour
- 3 cups Milk
- 2 cups Shredded Cheddar Cheese
- 1/2 tsp Salt, 1/4 tsp Pepper

Steps:
1. Cook macaroni according to package directions; drain and set aside.
2. In a saucepan, melt butter over medium heat. Whisk in flour and cook for 1 minute.
3. Gradually whisk in milk until the mixture thickens slightly (making a roux).
4. Remove from heat. Stir in cheddar cheese, salt, and pepper until melted and smooth.
5. Add the cooked macaroni to the cheese sauce and stir to coat. Serve immediately.
        """,
    },
    "Dessert": {
        "Apple Pie Recipe": """
Apple Pie Recipe
Ingredients:
- 1 box Refrigerated Pie Crusts (2 count)
- 6 medium Apples, peeled and sliced
- 1/2 cup Granulated Sugar
- 1/4 cup All-Purpose Flour
- 1 tsp Cinnamon
- 1 Tbsp Lemon Juice

Steps:
1. Preheat oven to 425°F (220°C). Place one pie crust in a 9-inch pie dish.
2. In a large bowl, toss apple slices with sugar, flour, cinnamon, and lemon juice.
3. Pour apple mixture into the crust. Top with the second pie crust, sealing and crimping the edges. Cut slits in the top.
4. Bake for 15 minutes, then reduce heat to 375°F (190°C) and bake for another 35-45 minutes until golden brown.
5. Let cool completely before slicing.
        """,
        "Pumpkin Pie Recipe": """
Pumpkin Pie Recipe
Ingredients:
- 1 (15 oz) can Pumpkin Puree
- 1 (14 oz) can Sweetened Condensed Milk
- 2 large Eggs
- 1 tsp Pumpkin Pie Spice
- 1 unbaked 9-inch Pie Crust

Steps:
1. Preheat oven to 425°F (220°C).
2. In a large bowl, whisk together pumpkin puree, sweetened condensed milk, eggs, and pumpkin pie spice until smooth.
3. Pour the mixture into the pie crust.
4. Bake for 15 minutes, then reduce oven temperature to 350°F (175°C) and continue baking for 35-40 minutes, or until a knife inserted near the center comes out clean.
5. Let cool completely on a wire rack before serving.
        """,
    }
}

def seed_initial_recipes(user):
    """
    Creates the hardcoded recipe categories and recipes for a new user
    if they do not already exist.
    """
    # Check if the "Entree" topic exists for this user as a flag
    if Topic.objects.filter(owner=user, text="Entree").exists():
        # Data already seeded for this user
        return

    # Seed the data
    for category_name, recipes in INITIAL_RECIPES.items():
        # Create the Topic (Category)
        topic = Topic.objects.create(
            text=category_name,
            owner=user,
            date_added=timezone.now()
        )

        for recipe_name, recipe_content in recipes.items():
            # Create the Entry (Recipe)
            # The entry text only needs the content, not the recipe name prefix,
            # since the recipe name will be extracted in models.py (which we will update next)
            # and is also displayed in the EntryForm placeholder.
            Entry.objects.create(
                topic=topic,
                text=recipe_content.strip(),
                date_added=timezone.now()
            )

# Create your views here.
def index(request):
    """The home page for the Recipe Book."""
    return render(request, 'learning_logs/index.html')

@login_required
def topics(request):
    """Show all recipe categories for the current user."""
    # Run the seeding function to ensure the hardcoded recipes exist for the user
    seed_initial_recipes(request.user)

    # Corrected: Filter topics only by the current user and order them.
    # The redundant line showing all topics has been removed.
    topics = Topic.objects.filter(owner=request.user).order_by('date_added')
    context = {'topics': topics}
    return render(request, 'learning_logs/topics.html', context)

@login_required
def topic(request, topic_id):
    """Show a single recipe category and all its recipes."""
    topic = Topic.objects.get(id=topic_id)
    # Make sure the topic (category) belongs to the current user.
    if topic.owner != request.user:
        raise Http404
    # Order entries (recipes) by most recently added first
    entries = topic.entry_set.order_by('-date_added')
    context = {'topic': topic, 'entries': entries}
    return render(request, 'learning_logs/topic.html', context)

@login_required
def new_topic(request):
    """Add a new recipe category."""
    if request.method != 'POST':
        # No data submitted; create a blank form.
        form = TopicForm()
    else:
        # POST data submitted; process data.
        form = TopicForm(data=request.POST)
        if form.is_valid():
            new_topic = form.save(commit=False)
            new_topic.owner = request.user
            new_topic.save()
            return redirect('learning_logs:topics')

    # Display a blank or invalid form.
    context = {'form': form}
    return render(request, 'learning_logs/new_topic.html', context)

@login_required
def new_entry(request, topic_id):
    """Add a new recipe to a particular category."""
    topic = Topic.objects.get(id=topic_id)

    if request.method != 'POST':
        # No data submitted; create a blank form.
        form = EntryForm()
    else:
        # POST data submitted; process data.
        form = EntryForm(data=request.POST)
        if form.is_valid():
            new_entry = form.save(commit=False)
            new_entry.topic = topic
            new_entry.save()
            return redirect('learning_logs:topic', topic_id=topic_id)

    # Display a blank or invalid form.
    context = {'topic': topic, 'form': form}
    return render(request, 'learning_logs/new_entry.html', context)

@login_required
def edit_entry(request, entry_id):
    """Edit an existing recipe."""
    entry = Entry.objects.get(id=entry_id)
    topic = entry.topic
    # Check if the topic (category) belongs to the current user.
    if topic.owner != request.user:
        raise Http404

    if request.method != 'POST':
        # Initial request; pre-fill form with the current entry (recipe).
        form = EntryForm(instance=entry)
    else:
        # POST data submitted; process data.
        form = EntryForm(instance=entry, data=request.POST)
        if form.is_valid():
            form.save()
            return redirect('learning_logs:topic', topic_id=topic.id)

    context = {'entry': entry, 'topic': topic, 'form': form}
    return render(request, 'learning_logs/edit_entry.html', context)