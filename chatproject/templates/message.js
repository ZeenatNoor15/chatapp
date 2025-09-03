CheckLoginAPI()
const roomid = localStorage.getItem('room_id')
if(!roomid){
    alert("No room is selected");
    window.location.href = 'index.html';
}
async function LoadMessage(){
    try{
        const res = await fetch(`http://127.0.0.1:8000/getmessage/${roomid}/`,{
            credentials : "include"
        });
        if(!res.ok) return;
        const data = await res.json()
        let html = "";
        data.forEach(msg => {
            // console.log(msg.sender_username)
            // console.log(msg.text)
            html += "<p><b>${msg.sender_username}</b>: ${msg.text}</p>";

        });
        document.getElementById('messages').innerHTML = html;

    }catch(error){
        console.error("Error in loading messages:", error);
    }
}

async function PostMessage(){
    document.getElementById('messageform').addEventListener('submit', async function(e){
        e.preventDefault();
        const message = document.getElementById('messagetext').value; 

        const csrftoken = getCookie('csrftoken');
        try{
            const res = await fetch('http://127.0.0.1:8000/sendmessage/', {
            method : "POST",
            credentials : "include",
            headers : {
                "Content-Type": "application/json",
                "X-CSRFToken" : csrftoken
            },
            body: JSON.stringify({
                "room_id" : roomid ,
                "text" : message
            })
        });
        if(res.ok){
            document.getElementById('messagetext').innerHTML = "";  
        LoadMessage(); 
        }
        }
        catch(error){
            alert("Something went wrong while posting message.");
        }
    }
    )
}
PostMessage()



setInterval(LoadMessage, 2000)