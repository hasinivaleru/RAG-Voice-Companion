alert("JavaScript is working!");


const uploadButton = document.getElementById("uploadButton");

const audioFileInput = document.getElementById("audioFile");

const transcriptBox = document.getElementById("transcript");


uploadButton.addEventListener("click", async (event) => {

    alert("UPLOAD BUTTON JAVASCRIPT IS RUNNING!");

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