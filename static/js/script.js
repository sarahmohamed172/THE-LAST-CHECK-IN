
// THE LAST CHECK-IN
// Main Game Navigation + Check-in


// ELEMENTS

const startButton = document.getElementById("startButton");

const homeSection = document.getElementById("homeSection");
const checkinSection = document.getElementById("checkinSection");

const checkinForm = document.getElementById("checkinForm");
const resultSection = document.getElementById("resultSection");

const expectedAge = document.getElementById("expectedAge");
const remainingYears = document.getElementById("remainingYears");

const hollowAge = document.getElementById("hollowAge");
const hollowMessage = document.getElementById("hollowMessage");

const errorMessage = document.getElementById("errorMessage");


// Store the latest player's information.

let playerData = null;


// 1. ENTER THE HOLLOW

startButton.addEventListener("click", () => {

    homeSection.classList.add("hidden");

    checkinSection.classList.remove("hidden");

    checkinSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });

});


// 2. GENERATE THE HOLLOW'S FICTIONAL ESTIMATE

function generateHollowEstimate(statisticalAge, currentAge) {

    // Generate a random offset between -8 and +18 years.

    const randomOffset = Math.floor(Math.random() * 27) - 8;

    // Add the random offset to the statistical estimate.

    let fictionalAge = Math.round(statisticalAge + randomOffset);

    // The fictional estimate must always be higher than current age.

    fictionalAge = Math.max(
        fictionalAge,
        currentAge + 1
    );

    return fictionalAge;

}


// 3. GENERATE A FUNNY MESSAGE

function getHollowMessage(fictionalAge) {

    if (fictionalAge < 40) {

        return "The keeper seems unusually impatient tonight.";

    }

    if (fictionalAge < 60) {

        return "The town has a few more plans for you.";

    }

    if (fictionalAge < 80) {

        return "The keeper says you are not leaving anytime soon.";

    }

    if (fictionalAge < 100) {

        return "Apparently, you have unfinished business here.";

    }

    return "The keeper has officially lost track of time.";

}


// 4. SUBMIT CHECK-IN INFORMATION

checkinForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    errorMessage.textContent = "";

    resultSection.classList.add("hidden");


    // Get player information.

    const age = document.getElementById("age").value.trim();

    const country = document.getElementById("country").value.trim();


    // Basic validation.

    if (age === "" || country === "") {

        errorMessage.textContent =
            "The keeper needs both details before proceeding.";

        return;

    }

    const numericAge = Number(age);

    if (
        !Number.isInteger(numericAge) ||
        numericAge < 0 ||
        numericAge > 100
    ) {

        errorMessage.textContent =
            "Please enter a valid age between 0 and 100.";

        return;

    }


    // Loading state.

    const submitButton = checkinForm.querySelector(
        "button[type='submit']"
    );

    const originalButtonHTML = submitButton.innerHTML;

    submitButton.disabled = true;

    submitButton.innerHTML =
        "<span>CONSULTING THE RECORDS...</span>";


    try {

        // Send information to Flask.

        const response = await fetch("/api/check-in", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                age: numericAge,
                country: country
            })

        });


        const result = await response.json();


        if (!response.ok) {

            throw new Error(
                result.error || "The records could not be found."
            );

        }


        // Read the server's statistical calculations.

        const estimatedAge = Number(result.expected_age);

        const yearsLeft = Number(
            result.remaining_life_expectancy
        );


        if (
            !Number.isFinite(estimatedAge) ||
            !Number.isFinite(yearsLeft)
        ) {

            throw new Error(
                "The town returned an invalid record. Please try again."
            );

        }


        // Generate a separate fictional estimate.

        const fictionalAge = generateHollowEstimate(
            estimatedAge,
            numericAge
        );


        // Save the player's information.

        playerData = {

            age: numericAge,

            country: result.country,

            year: result.year,

            expectedAge: estimatedAge,

            remainingYears: yearsLeft,

            periodType: result.period_type,

            hollowAge: fictionalAge

        };


        // Save everything in the current browser session.

        sessionStorage.setItem(
            "lastCheckIn",
            JSON.stringify(playerData)
        );


        // Display the fictional estimate first.

        hollowAge.textContent =
            `${fictionalAge} years`;

        hollowMessage.textContent =
            getHollowMessage(fictionalAge);


        // Display the real statistical estimate underneath.

        expectedAge.textContent =
            `${estimatedAge.toFixed(1)} years`;

        remainingYears.textContent =
            `Estimated remaining life expectancy: ${yearsLeft.toFixed(1)} years`;


        // Move to the result scene.

        checkinSection.classList.add("hidden");

        resultSection.classList.remove("hidden");

        resultSection.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });


    } catch (error) {

        console.error("Check-in error:", error);

        errorMessage.textContent = error.message;


    } finally {

        // Restore the submit button.

        submitButton.disabled = false;

        submitButton.innerHTML = originalButtonHTML;

    }

});
