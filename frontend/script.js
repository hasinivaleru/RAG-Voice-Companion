const uploadButton = document.getElementById("uploadButton");

const audioFileInput = document.getElementById("audioFile");

const transcriptBox = document.getElementById("transcript");


uploadButton.addEventListener("click", async (event) => {

    event.preventDefault();


    // Get the selected audio file

    const file = audioFileInput.files[0];


    // Check if a file was selected

    if (!file) {

        alert("Please select an audio file first.");

        return;
    }


    // Create FormData

    const formData = new FormData();

    formData.append("audio", file);


    // Show loading message

    transcriptBox.textContent =
        "⏳ Uploading and transcribing audio...\n\nPlease wait.";


    try {

        // Send the audio file to Flask

        const response = await fetch(
            "http://127.0.0.1:5000/upload",
            {
                method: "POST",
                body: formData
            }
        );


        // Show response status in browser console

        console.log(
            "Response status:",
            response.status
        );


        // Convert Flask response to JavaScript object

        const data = await response.json();


        // Show Flask response in browser console

        console.log(
            "Response from Flask:",
            data
        );


        // Check for an error from Flask

        if (data.error) {

            transcriptBox.textContent =
                "❌ Error:\n\n" + data.error;

            return;
        }


        // Check whether transcript exists

        if (!data.transcript) {

            transcriptBox.textContent =
                "❌ Flask did not return a transcript.";

            return;
        }


        // Display transcript on website

        transcriptBox.textContent =
            data.transcript;

    }


    catch (error) {

        console.error(
            "Connection error:",
            error
        );


        transcriptBox.textContent =
            "❌ Could not connect to the Python backend.\n\n" +
            error;

    }

});


// --------------------------------------------------
// ASK A QUESTION
// --------------------------------------------------

const askButton = document.getElementById("askButton");

const questionInput = document.getElementById("questionInput");

const answersBox = document.getElementById("answers");


askButton.addEventListener("click", async (event) => {

    event.preventDefault();


    // Get the typed question

    const question = questionInput.value.trim();


    // Check if a question was typed

    if (!question) {

        answersBox.textContent =
            "❌ Please type a question first.";

        return;
    }


    // Show loading message

    answersBox.textContent =
        "⏳ Searching the transcript...\n\nPlease wait.";


    try {

        // Send the question to Flask

        const response = await fetch(
            "http://127.0.0.1:5000/ask",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    question: question
                })
            }
        );


        // Convert Flask response to JavaScript object

        const data = await response.json();


        // Check for an error from Flask

        if (data.error) {

            answersBox.textContent =
                "❌ Error:\n\n" + data.error;

            return;
        }


        // Check whether results exist

        if (!data.results || data.results.length === 0) {

            answersBox.textContent =
                "❌ No matching chunks found.";

            return;
        }


        // Build the display text: answer first, then chunks

        let displayText = "💬 ANSWER:\n\n" +
            (data.answer || "No answer generated.") +
            "\n\n============================\n\n" +
            "🔎 RETRIEVED CHUNKS:\n\n";

        for (let i = 0; i < data.results.length; i++) {

            const result = data.results[i];

            displayText +=
                "TOP " + (i + 1) + " (score: " +
                result.score.toFixed(2) + ")\n\n" +
                result.chunk + "\n\n-------------------\n\n";
        }


        // Display the results

        answersBox.textContent = displayText.trim();

    }


    catch (error) {

        console.error(
            "Connection error:",
            error
        );


        answersBox.textContent =
            "❌ Could not connect to the Python backend.\n\n" +
            error;

    }

});