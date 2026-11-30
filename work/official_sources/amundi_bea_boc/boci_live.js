ï»¿$(document).ready(function () {

    $(".cms_container").removeClass("cms_container");

    $(".row.cb-row.ly--content__container").each(function () {
        var _this = $(this);

        if (!_this.hasClass('no-action')) {
            var _thisHtml = _this.removeClass("ly--content__container").prop('outerHTML');

            var new_Html = `<div class="ly--content__container">${_thisHtml}</div>`

            _this.html(new_Html);
        }

    })

    $("div.wrapper>div>.row.cb-row").each(function () {

        var _this = $(this);
        var _child = _this.children();

        if (_child.hasClass("col-md-4") || _child.hasClass("col-md-6")) {
            var _thisHtml = _this.prop('outerHTML');

            var new_Html = `<div class="ly--content__container">${_thisHtml}</div>`

            _this.html(new_Html);
        }
    })

    $(".row.cb-row").each(function () {
        var _this = $(this);
        var _child = _this.children();
        if (_child.hasClass("ly--content__container") && _child.children().hasClass("row") && _child.children().hasClass("cb-row")) {
            _this.removeClass("row")
            _this.removeClass("cb-row")
        }

    })

    $(".row.cb-row").each(function () {
        var _this = $(this);

        if (_this.hasClass("contact-info__wrapper")) {
            _this.parent().parent().addClass("contact-info__wrapper");
        }

        if (_this.children().hasClass("col-md-12")) {
            _this.removeClass("row");
        }


    })

    $(".cb-row .col-md-12 .sitemap").each(function () {
        var _this = $(this);
        _this.removeClass("ly--content__container");

    })

    $("[data-bg-img]").each(function () {
        var _this = $(this)
        var imgURL = _this.attr("data-bg-img");
        _this.css('background-image', `url('${imgURL}')`);
    })

    $("[data-style]").each(function () {
        var _this = $(this)
        var style = _this.attr("data-style");
        var styleArr = style.split(";");
        $.each(styleArr, function (index, value) {

            if (value != "") {
                var styleKeyValue = value.split(":");
                if (styleKeyValue[0]) {
                    try {
                        _this.css(styleKeyValue[0].toLowerCase().trim(), styleKeyValue[1].toLowerCase().trim());
                    } catch {
                    }
                }
            }

        })
    })

    //$(".home-banner").each(function () {
    //    var id = $(this).attr("id");
    //    initHomeBanner("#" + id);
    //})

    setTimeout(function () {
        var dbImg = $(".home-news__cover--wrapper").attr("data-bg-img");
        $(".home-news__cover--img--wrapper.home-news__cover--mobile").css("background-image", `url('${dbImg}')`)
    }, 100)

    var mobioleAppEle = $(".footer--sitemap__col .isMobileApp").parentsUntil('.footer--sitemap__col').parent()

    mobioleAppEle.removeClass('col-6').addClass('col-12');

    var mobileHtml = mobioleAppEle.children().eq(0).prop('outerHTML')

    mobioleAppEle.children().eq(0).prop('outerHTML', `<div class="p footer--sitemap__title fwBold">${mobileHtml}</div>`)
    

    // align center
    $(".flex.flex-col.justify-center.items-center").addClass("d-flex").addClass("justify-content-center").addClass("align-items-center");
});

//function updateAllCookiesWithSecureFlag() {
//    var cookies = document.cookie.split(";");

//    cookies.forEach(function (cookie) {
//        var cookieParts = cookie.split("=");
//        var cookieName = cookieParts[0].trim();
//        var cookieValue = cookieParts[1];

//        if (cookieName) {
//            document.cookie = cookieName + "=" + cookieValue + "; path=/; Secure; SameSite=Lax";
//        }

//    });
//}

//updateAllCookiesWithSecureFlag();