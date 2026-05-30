const searchInput = document.getElementById('searchInput');

if(searchInput){

    searchInput.addEventListener('keyup', function(){

        let filter = searchInput.value.toLowerCase();
        let table = document.getElementById('myTable');
        let tr = table.getElementsByTagName('tr');

        for(let i = 1; i < tr.length; i++){

            let text = tr[i].textContent.toLowerCase();

            if(text.indexOf(filter) > -1){
                tr[i].style.display = '';
            }
            else{
                tr[i].style.display = 'none';
            }
        }
    });
}