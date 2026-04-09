document.addEventListener('DOMContentLoaded', () => {
    // Initialize Lucide Icons
    lucide.createIcons();

    // Elements
    const dateInput = document.getElementById('menu-date');
    const bfastGrid = document.getElementById('breakfast-grid');
    const lunchGrid = document.getElementById('lunch-grid');
    const dinnerGrid = document.getElementById('dinner-grid');
    
    // Modal Elements
    const modal = document.getElementById('prediction-modal');
    const closeModal = document.getElementById('close-modal');
    const modalDishName = document.getElementById('modal-dish-name');
    const modalMealName = document.getElementById('modal-meal-name');
    const predServings = document.getElementById('pred-servings');
    const predKg = document.getElementById('pred-kg');
    const ingredientsList = document.getElementById('ingredients-list');

    // Set Default Date (Tomorrow)
    const tomorrow = new Date();
    tomorrow.setDate(tomorrow.getDate() + 1);
    const dateString = tomorrow.toISOString().split('T')[0];
    dateInput.value = dateString;

    // Fetch Menu
    const fetchMenu = async (date) => {
        try {
            const res = await fetch(`/api/menu?date=${date}`);
            const data = await res.json();
            renderMenu(data.menu);
        } catch (error) {
            console.error("Error fetching menu:", error);
        }
    };

    const renderMenu = (menu) => {
        const createCard = (dish) => `
            <div class="dish-card" onclick="openPrediction(${dish.id})">
                <h4 class="dish-name">${dish.name}</h4>
                <div class="dish-meta">
                    <i data-lucide="calculator"></i>
                    <span>Click to predict amount</span>
                </div>
            </div>
        `;

        bfastGrid.innerHTML = menu.Breakfast.map(createCard).join('');
        lunchGrid.innerHTML = menu.Lunch.map(createCard).join('');
        dinnerGrid.innerHTML = menu.Dinner.map(createCard).join('');
        lucide.createIcons();
    };

    // Predict
    window.openPrediction = async (dishId) => {
        try {
            const res = await fetch(`/api/predict`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    dish_id: dishId,
                    date: dateInput.value,
                    leave_count: 30 // hardcoded for demo or read from UI
                })
            });
            
            const data = await res.json();
            if(data.error) {
                alert(data.error);
                return;
            }

            // Populate Modal
            modalDishName.textContent = data.dish_name;
            modalMealName.textContent = data.meal;
            
            // Animate Numbers
            animateValue(predServings, 0, data.predicted_servings, 1000);
            animateValue(predKg, 0, data.predicted_kg, 1000, true);

            // Populate Ingredients
            ingredientsList.innerHTML = '';
            for (const [ingredient, qty] of Object.entries(data.ingredients)) {
                ingredientsList.innerHTML += `
                    <li class="ingredient-item">
                        <span class="ingredient-name">${ingredient.replace(' (Kg)', '').replace(' (L)', '')}</span>
                        <span class="ingredient-qty">${qty} ${ingredient.includes('(L)') ? 'L' : 'Kg'}</span>
                    </li>
                `;
            }

            modal.classList.add('active');
        } catch (error) {
            console.error("Prediction Error:", error);
        }
    };

    // Close Modal
    closeModal.addEventListener('click', () => {
        modal.classList.remove('active');
    });

    modal.addEventListener('click', (e) => {
        if(e.target === modal) modal.classList.remove('active');
    });

    dateInput.addEventListener('change', (e) => {
        fetchMenu(e.target.value);
    });

    // Helper: Number Animation
    function animateValue(obj, start, end, duration, isFloat = false) {
        let startTimestamp = null;
        const step = (timestamp) => {
            if (!startTimestamp) startTimestamp = timestamp;
            const progress = Math.min((timestamp - startTimestamp) / duration, 1);
            
            // Easing out cubic
            const easeOut = 1 - Math.pow(1 - progress, 3);
            let current = start + easeOut * (end - start);
            
            if (isFloat) {
                obj.textContent = current.toFixed(2) + ' Kg';
            } else {
                obj.textContent = Math.floor(current);
            }
            
            if (progress < 1) {
                window.requestAnimationFrame(step);
            } else {
                obj.textContent = isFloat ? end.toFixed(2) + ' Kg' : Math.floor(end);
            }
        };
        window.requestAnimationFrame(step);
    }

    // Initial Load
    fetchMenu(dateInput.value);
});
