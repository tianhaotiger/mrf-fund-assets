ï»¿
function _turnstileCb() {
    let lang = $("html").attr("lang") === "tc" ? "zh-tw" : "en-us";
    if ($("#myWidget").length) {
        turnstile.render('#myWidget', {
            sitekey: $("body").attr("site-key"),
            language: lang,
            theme: 'light',
        });
    }
}

function onTurnstileSuccess(token) {
    const submitButton = document.getElementById("submitButton");
    submitButton.classList.remove("primary--disable");
    document.getElementById("demo-form").dataset.token = token;
}

$(document).ready(function () {
    $(".home-news__wrapper").each(function () {
        var id = $(this).attr("id");
        initHomeNewsSlider("#" + id);
    });

    $("#filterYear input[type='checkbox']").on('change', function () {

        var _thisCheckBox = $(this);
        if (_thisCheckBox.attr("id") == "allyear") {
            return;
        }

        $(".news-listing__table__body tr.news-listing__table__row").hide();
        $(".news-listing__table__body tr.news-listing__table__row__spacer").hide();

        var checkAll = true
        $("#filterYear input[type='checkbox']").each(function () {
            var _this = $(this);

            if (_this.attr("id") == "allyear") {
                return;
            }

            if (_this.prop("checked") == true) {
                var _val = _this.val();
                $(`.news-listing__table__body tr.news-listing__table__row[data-year='${_val}']`).show();
                $(`.news-listing__table__body tr.news-listing__table__row__spacer[data-year='${_val}']`).show();
            } else {
                checkAll = false;
            }
        })

        $("#allyear").prop("checked", checkAll);
        $("#allyear").attr("checked", checkAll);

    })

    $("#filterYear #allyear").on('change', function () {
        $(".news-listing__table__body tr.news-listing__table__row").hide();
        $(".news-listing__table__body tr.news-listing__table__row__spacer").hide();

        if ($("#allyear").prop("checked")) {
            $("#filterYear input[type='checkbox']").prop("checked", true);
            $("#filterYear input[type='checkbox']").attr("checked", true);
            $("#filterYear input[type='checkbox']").each(function () {
                var _this = $(this);

                var _val = _this.val();
                $(`.news-listing__table__body tr.news-listing__table__row[data-year='${_val}']`).show();
                $(`.news-listing__table__body tr.news-listing__table__row__spacer[data-year='${_val}']`).show();
            })
        } else {
            $("#filterYear input[type='checkbox']").prop("checked", false);
            $("#filterYear input[type='checkbox']").attr("checked", false);
        }

    });

    $("#contact-us-form, #demo-form").on('submit', function (event) {
        const token = document.getElementById("demo-form").dataset.token;

        if (!token) {
            alert("Please complete the verification.");
            return;
        }

        event.preventDefault();

        var type = $("input[name='type']:checked").val();
        var typeText = $("input[name='type']:checked").parent().find(".input--radio__txt").text();
        var name = $("input[name='name']").val();
        var email = $("input[name='email']").val();
        var tel = $("input[name='tel']").val();
        var fax = $("input[name='fax']").val();
        var branch = $("input[name='branch']").val();
        var detail = $("textarea[name='detail']").val();
        var otp = $("input[name='otp']").val();
        var lang = $("html").attr("lang");
        var encryptCode = token;

        $.ajax({
            method: 'POST',
            url: '/en/ContactUs/FormSubmit',
            data: {
                type: type,
                typeText: typeText,
                name: name,
                email: email,
                tel: tel,
                fax: fax,
                branch: branch,
                detail: detail,
                otp: otp,
                lang: lang,
                EncryptCode: encryptCode,
            },
            success: function (resp) {
                if (resp.text == "IncorrectCode") {
                    alert(resp.message);
                    turnstile.reset("#myWidget");
                    // Re-disable the submit button
                    document.getElementById("submitButton").classList.add("primary--disable");
                    // Clear the stored token
                    delete document.getElementById("loginForm").dataset.token;
                } else if (resp.text == "ok") {
                    window.location.href = resp.url;
                } else if (resp.text == "failed") {
                    turnstile.reset("#myWidget");
                    // Re-disable the submit button
                    document.getElementById("submitButton").classList.add("primary--disable");
                    // Clear the stored token
                    delete document.getElementById("demo-form").dataset.token;
                }
            },
            error: function (resp, code) {
                turnstile.reset("#myWidget");
                // Re-disable the submit button
                document.getElementById("submitButton").classList.add("primary--disable");
                // Clear the stored token
                delete document.getElementById("loginForm").dataset.token;
            }
        })

        return false;
    })

    $(".btn-download > a.btn-download__btn").on('click', function (e) {
        var startDate = $(".highcharts-range-selector[name='min']").val();
        var endDate = $(".highcharts-range-selector[name='max']").val();
        var _this = $(this);
        var _href = _this.attr('href');

        if (startDate && endDate) {
            e.preventDefault();

            // æª¢æ¥åå§ href æ¯å¦å·²ç¶æ query string
            var separator = _href.indexOf('?') === -1 ? '?' : '&';
            var newHref = `${_href}${separator}startDate=${startDate}&endDate=${endDate}`;

            window.location = newHref;
            //window.open(newHref, '_blank');
        }
        else {
            // Remove target attribute
            if (_href == '#' || _href == null || _href.length === 0)
                _this.removeAttr('target');
        }
    });

})


setTimeout(function () {
    $(".collapse--text").on('click', function () {
        $(this).toggleClass('active');
    })
}, 300)