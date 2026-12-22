
(function () {
    "use strict";

    console.log("Order auto refresh loaded");

    const isOrderListPage =
        window.location.pathname.endsWith("/admin/drinkapp/order/");

    if (!isOrderListPage) {
        console.log("Not order list page");
        return;
    }

    const changelist = document.querySelector("#changelist");

    if (!changelist) {
        console.log("Changelist not found");
        return;
    }

    const message = document.createElement("div");

    message.textContent = "AUTO REFRESH ENABLED - 10 SECONDS";
    message.style.cssText =
        "padding:12px;margin:12px 0;background:#dff0d8;color:#333;font-weight:bold;";

    changelist.parentNode.insertBefore(message, changelist);

    console.log("Auto refresh started");

    setInterval(function () {
        console.log("Refreshing order list...");
        window.location.reload();
    }, 10000);

})();
