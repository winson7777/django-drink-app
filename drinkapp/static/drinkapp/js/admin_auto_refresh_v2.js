
(function () {
    "use strict";

    const REFRESH_INTERVAL = 10;

    // 只在訂單列表執行
    if (window.location.pathname !== "/admin/drinkapp/order/") {
        return;
    }

    let seconds = REFRESH_INTERVAL;

    // 找出訂單狀態欄位
    function getStatusFields() {
        return document.querySelectorAll(
            '#changelist-form select[name$="-status"]'
        );
    }

    // 比較目前狀態與原始狀態
    function hasUnsavedChanges() {
        const fields = getStatusFields();

        for (const field of fields) {
            const originalOption = Array.from(field.options)
                .find(option => option.defaultSelected);

            const originalValue = originalOption
                ? originalOption.value
                : "";

            if (field.value !== originalValue) {
                return true;
            }
        }

        return false;
    }

    // 建立倒數提示
    const message = document.createElement("div");

    message.id = "auto-refresh-message";
    message.style.cssText = `
        padding: 12px;
        margin: 12px 0;
        background: #dff0d8;
        color: #333;
        font-weight: bold;
        border-radius: 5px;
    `;

    const container = document.querySelector("#content");

    if (container) {
        container.insertBefore(message, container.firstChild);
    }

    console.log("Auto refresh with edit protection started");

    // 每秒更新倒數
    window.setInterval(function () {

        if (hasUnsavedChanges()) {
            message.textContent =
                "AUTO REFRESH PAUSED - Unsaved changes";
            return;
        }

        message.textContent =
            "AUTO REFRESH ENABLED - Refreshing in " +
            seconds + " seconds";

        seconds--;

        if (seconds < 0) {
            window.location.reload();
        }

    }, 1000);

})();
