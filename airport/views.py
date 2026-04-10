from django.shortcuts import render, redirect
from .models import Airport, Route
from .forms import AirportRouteForm
from collections import deque


# Add route and create airport if needed
def add_route(request):
    form = AirportRouteForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        airport_code = form.cleaned_data['airport_code'].strip().upper()
        parent = form.cleaned_data['parent']
        duration = form.cleaned_data['duration']

        # get or create child airport
        child, _ = Airport.objects.get_or_create(name=airport_code)

        # avoid same parent and child
        if parent == child:
            form.add_error(None, "Parent and child cannot be the same")
            return render(request, 'add_route.html', {'form': form})

        # avoid duplicate route
        if Route.objects.filter(parent=parent, child=child).exists():
            form.add_error(None, "This route already exists")
            return render(request, 'add_route.html', {'form': form})

        # check left and right availability
        left_exists = Route.objects.filter(parent=parent, position='left').exists()
        right_exists = Route.objects.filter(parent=parent, position='right').exists()

        # assign position
        if not left_exists:
            position = 'left'
        elif not right_exists:
            position = 'right'
        else:
            form.add_error(None, "Both sides already filled")
            return render(request, 'add_route.html', {'form': form})

        # save route
        Route.objects.create(
            parent=parent,
            child=child,
            position=position,
            duration=duration
        )

        return redirect('add_route')

    return render(request, 'add_route.html', {'form': form})


# find nth node in given direction
def find_nth_node(start, direction, n):
    current = start

    for _ in range(n):
        route = Route.objects.filter(parent=current, position=direction).first()

        if not route:
            return None

        current = route.child

    return current


# search node or distance from root A
def search_node(request):
    result_node = None
    distance = None

    # get root node A
    try:
        root = Airport.objects.get(name='A')
    except Airport.DoesNotExist:
        root = None

    if request.method == 'POST' and root:
        try:
            direction = request.POST.get('direction')
            value = request.POST.get('value').strip().upper()

            # if input is number
            if value.isdigit():
                n = int(value)
                current = root
                distance = 0

                for _ in range(n):
                    route = Route.objects.filter(parent=current, position=direction).first()

                    if not route:
                        current = None
                        distance = None
                        break

                    distance += route.duration
                    current = route.child

                result_node = current

            # if input is node name
            else:
                target = Airport.objects.get(name=value)

                # find distance using shortest path
                distance = shortest_path(root, target)
                result_node = target

        except (Airport.DoesNotExist, ValueError):
            result_node = None
            distance = None

    return render(request, 'search.html', {
        'result_node': result_node,
        'distance': distance
    })


# find longest path using recursion
def find_longest_path(node):
    routes = Route.objects.filter(parent=node)

    if not routes.exists():
        return 0

    max_distance = 0

    for route in routes:
        distance = route.duration + find_longest_path(route.child)
        max_distance = max(max_distance, distance)

    return max_distance


# show longest path from root A
def longest_path_view(request):
    result = 0

    try:
        root = Airport.objects.get(name='A')
        result = find_longest_path(root)
    except Airport.DoesNotExist:
        result = 0

    return render(request, 'longest.html', {'result': result})


# shortest path using BFS (both directions)
def shortest_path(start, end):
    queue = deque([(start, 0)])
    visited = set()

    while queue:
        node, dist = queue.popleft()

        if node == end:
            return dist

        visited.add(node.id)

        # forward direction
        for route in Route.objects.filter(parent=node):
            if route.child.id not in visited:
                queue.append((route.child, dist + route.duration))

        # backward direction
        for route in Route.objects.filter(child=node):
            if route.parent.id not in visited:
                queue.append((route.parent, dist + route.duration))

    return None


# find shortest distance between two nodes
def shortest_path_view(request):
    result = None
    airports = Airport.objects.all()

    if request.method == 'POST':
        try:
            start_name = request.POST.get('start')
            end_name = request.POST.get('end')

            start = Airport.objects.get(name=start_name)
            end = Airport.objects.get(name=end_name)

            result = shortest_path(start, end)

        except (Airport.DoesNotExist, ValueError):
            result = None

    return render(request, 'shortest.html', {
        'result': result,
        'airports': airports
    })