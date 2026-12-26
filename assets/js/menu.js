// Menu a comparsa su schermi stretti. Senza JavaScript i link restano visibili.
(function(){var b=document.querySelector('.menu-button'),n=document.getElementById('menu');b.hidden=false;
function set(o){b.setAttribute('aria-expanded',o)}
function open(){return b.getAttribute('aria-expanded')==='true'}
b.addEventListener('click',function(){set(!open())});
n.addEventListener('click',function(e){if(e.target.closest('a'))set(false)});
document.addEventListener('click',function(e){if(!e.target.closest('.site-header'))set(false)});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&open()){set(false);b.focus()}})})();
