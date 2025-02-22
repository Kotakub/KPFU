var current_Day;
var countBlocks = 1
var Repeat = 3
var Windov = 2

function onLoad() {
    date_list()
    chooseRepeat(Repeat)
    chooseWindow(Windov)
}

function chooseRepeat(number) {
    document.getElementById(`Repeat_${number}`).style.border = "";
    for (var i = 1; i < 4; i++)
        if (i != number)
            document.getElementById(`Repeat_${i}`).style.border = "none";
    Repeat = number
}

function chooseWindow(number) {
    document.getElementById(`Window_${number}`).style.border = "";
    for (var i = 1; i < 4; i++)
        if (i != number)
            document.getElementById(`Window_${i}`).style.border = "none";
    Windov = number
}

function date_list() {
    var today = new Date()
    current_Day = today.getDay()


    if (today.getDay() != 0)
        document.getElementById("date_circle_7").style.border = "none";
    for (var i = 1; i < 7; i++)
        if (today.getDay() != i)
            document.getElementById(`date_circle_${i}`).style.border = "none";




    var Monday = new Date(today)
    Monday.setDate(today.getDate() - (today.getDay() - 1))
    var Tuesday = new Date(today)
    Tuesday.setDate(today.getDate() - (today.getDay() - 2))
    var Wednesday = new Date(today)
    Wednesday.setDate(today.getDate() - (today.getDay() - 3))
    var Thursday = new Date(today)
    Thursday.setDate(today.getDate() - (today.getDay() - 4))
    var Friday = new Date(today)
    Friday.setDate(today.getDate() - (today.getDay() - 5))
    var Saturday = new Date(today)
    Saturday.setDate(today.getDate() - (today.getDay() - 6))
    var Sunday = new Date(today)
    Sunday.setDate(today.getDate() - (today.getDay() - 7))

    document.getElementById("date_circle_1").innerHTML = `${Monday.getDate()}.${Monday.getMonth() + 1}`
    document.getElementById("date_circle_2").innerHTML = `${Tuesday.getDate()}.${Tuesday.getMonth() + 1}`
    document.getElementById("date_circle_3").innerHTML = `${Wednesday.getDate()}.${Wednesday.getMonth() + 1}`
    document.getElementById("date_circle_4").innerHTML = `${Thursday.getDate()}.${Thursday.getMonth() + 1}`
    document.getElementById("date_circle_5").innerHTML = `${Friday.getDate()}.${Friday.getMonth() + 1}`
    document.getElementById("date_circle_6").innerHTML = `${Saturday.getDate()}.${Saturday.getMonth() + 1}`
    document.getElementById("date_circle_7").innerHTML = `${Sunday.getDate()}.${Sunday.getMonth() + 1}`

}




function newLesson() {
    var firstOne = document.getElementById(`lesson_block_${countBlocks}`)
    var copy = firstOne.cloneNode(true)
    copy.id = `lesson_block_${countBlocks + 1}`



    document.getElementById("main_page_id").appendChild(copy)
    document.getElementById(`lesson_block_${countBlocks}`).setAttribute('onclick', 'comment()')
    countBlocks += 1
    popup()
}

function iWantThisDay(day) {
    document.getElementById(`date_circle_${day}`).style.border = "";
    document.getElementById(`date_circle_${current_Day}`).style.border = "none";
    current_Day = day
    // Дальше меняются пары
}



function popup() {
    var popup = document.getElementById("popup");
    if (popup.style.display != 'flex')
        popup.style.display = 'flex';
    else
        popup.style.display = 'none';

}
function closePopup() {
    document.getElementsByClassName('popup').setAttribute('display', 'none');
}
function comment() {
    console.log("eto pizdec")
}