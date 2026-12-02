// Collapsible sections (the news archive): clicking the heading shows or hides the block after it.
document.querySelectorAll(".my-accordion").forEach(function (heading) {
    heading.addEventListener("click", function () {
        var panel = heading.nextElementSibling;
        if (panel) {
            panel.hidden = !panel.hidden;
            heading.classList.toggle("active", !panel.hidden);
        }
    });
});
