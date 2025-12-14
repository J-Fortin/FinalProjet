/* Static JavaScript File */

function deletePortfolio(PortfolioId) {
    fetch("/deletePortfolio", {
        method: 'POST',
        body: JSON.stringify({PortfolioId: PortfolioId}),
    }).then((_res) => {
        if (window.location.pathname === "/admin") {
            window.location.href = "/admin";
        } else {
            window.location.href = "/portfolio";
        }
    });
}

function deleteMessage(messageId) {
    fetch("/deleteMessage", {
        method: 'POST',
        body: JSON.stringify({messageId: messageId}),
    }).then((_res) => {
        if (window.location.pathname === "/admin") {
            window.location.href = "/admin";
        } else {
            window.location.href = "/message";
        }
    });
}

function deleteUser(userId) {
    fetch("/deleteUser", {
        method: 'POST',
        body: JSON.stringify({userId: userId}),
    }).then((_res) => {
        if (window.location.pathname === "/admin") {
            window.location.href = "/admin";
        } else {
            window.location.href = "/login";
        }
    });
}

function deleteCompany(companyId) {
    fetch("/deleteCompany", {
        method: 'POST',
        body: JSON.stringify({companyId: companyId}),
    }).then((_res) => {
        if (window.location.pathname === "/admin") {
            window.location.href = "/admin";
        } else {
            window.location.href = "/login";
        }
    });
}

function changePassword(newPassword) {
    fetch("/changePassword", {
        method: 'POST',
        body: JSON.stringify({newPassword: newPassword}),
    }).then((_res) => {
        window.location.href = "/changepassword";
    });
}

function promoteToAdmin(userId) {
    fetch("/promoteToAdmin", {
        method: 'POST',
        body: JSON.stringify({userId: userId}),
    }).then((_res) => {
        window.location.href = "/admin";
    });
}

function demoteFromAdmin(userId) {
    fetch("/demoteFromAdmin", {
        method: 'POST',
        body: JSON.stringify({userId: userId}),
    }).then((_res) => {
        window.location.href = "/admin";
    });
}
