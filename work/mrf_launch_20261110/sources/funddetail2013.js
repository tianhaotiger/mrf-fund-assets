var APPHostUrl = "https://myspace.51fund.com/myspace";
var fundToday = new Date(), fundDate = formateDate(new Date());
var SPETFCodes = ['513630']

function getRiseFallStyle(data) {
    if (data != null && data != "") return data.substring(0, 1) == "-" ? "greenNum" : "redNum"; else return "";
}

var fundnetlist = new Array();
JS51found = {}
JS51found.main = (function () {
    var init = function () {
        headerNav();
        topNav();
        tab2RightNav();
        initphb();
        initnetvalue();
        initnetvalue1();
        goTopEx();
        productNavShow();
        Product_rightNavConShow();
        SPETFAddTip()
    }

    function SPETFAddTip() {
        if (SPETFCodes.includes(currentFundCode)) {
            $('#etfSPDisclaimer').show()
        }
    }

    function headerNav() {
        $('.headLinks ul li').mouseover(function () {
            $(this).find('div').show();

        })
        $('.headLinks ul li').mouseleave(function () {
            $(this).find('div').hide();

        })

    }

    function topNav() {
        $('.navUl li').mouseover(function () {
            $(this).find('div').show();
            $(this).find('.navlink').addClass('active');
        })
        $('.navUl li').mouseleave(function () {
            $(this).find('div').hide();
            $(this).find('.navlink').removeClass('active');
        })
    }

    function tab2RightNav() {
        $('.Pt3Con_title li').hover(function () {
            $('.Pt3Con_title li').removeClass('active');
            $(this).addClass('active');
            if ($(this).hasClass('nav1_li')) {
                //$('.Pt3Con_title li').find('ul').hide();
                //$('.Pt3Con_title li').find('span').removeClass('active');
                $('#sgph').show();
                $('#dtph').hide();
                //$(this).find('span').addClass('active');
            } else {
                $('#sgph').hide();
                $('#dtph').show();
            }
        })
    }

    function initphb() {
        $.get('/images/fundphb/fundphb1.xml', function (data) {
            var s = "";
            var da = new Array(6, 2);
            $(data).find('value').each(function (i) {
                var fundCode = $(this).attr('xid');
                var fundName = $(this).text();
                da[i] = new Array(fundCode, fundName);
            });
            var offset = da.length / 2;
            for (i = 0; i < 3; i++)
                s += "<li class='ranked_item'><a href='/fund/" + da[i][0] + "' target='_blank'><div class='ranked_list fl'></div><span class='ranked_list_font fl'>" + da[i][1] + "</span><div class='ranked_list_pregress fl'><div class='progress' style='width:" 
                + (da[i + offset][1] * 90 / da[offset][1]) + "px; height: 15px; background: #CEA879;' ></div></div></a></li>";
            $("#sgph").append(s);
            s = "";
            da = new Array(6, 2);
            offset = da.length / 2;
            $(data).find('value').each(function (i) {
                var fundCode = $(this).attr('xid');
                var fundName = $(this).text();
                da[i] = new Array(fundCode, fundName);
            });
            for (i = 0; i < 3; i++)
                s += "<li><p><a href='/fund/" + da[i][0] + "' target='_blank'>" + (3 - i) + ". " + da[i][1] + "</a></p><span style='width:" + (i == 2 ? 90 : (da[i + offset][1] * 90 / da[offset][1])) + "px'></span></li>";
            $("#dtph").append(s);
        });
    }

    function getFundType(str) {
        str = str.replace("基金", "");
        if (str == "平衡型") str = "混合型";
        if (str == "货币市场") str = "货币型";
        return str;
    }

    function initnetvalue1() {
        $.get('/images/fund/fund_2697.xml', function (data) {
            var s = "";
            var gpSum = 0, hhSum = 0, zqSum = 0, qdSum = 0, hbSum = 0;
            var objName = "", bgColor = "";
            $(data).find('Fund').each(function (i) {
                var Fund_code = $(this).attr("Fund_code");
                if (Fund_code == currentFundCode) {
                    $("#xiangqing")
                        .attr('href', 'https://www.cifm.com/fund/' + Fund_code + '');
                    //$("#jjgg").attr('href','https://www.cifm.com/fund/'+Fund_code+'?enterId=5');
                    //$("#fljg").attr('href','https://www.cifm.com/fund/'+Fund_code+'?enterId=4');

                    var shortname = $(this).attr('shortname');
                    var Fund_name = $(this).attr('Fund_name');
                    var Fund_qcode = $(this).attr('Fund_qcode');
                    var Fund_desc = $(this).attr('Fund_desc');
                    var Fund_currency = $(this).attr('Fund_currency');
                    var Fund_investtype = $(this).attr('Fund_investtype');
                    var Fund_risklevel = $(this).attr('Fund_risklevel');
                    var Fund_eatablishment = $(this).attr('Fund_eatablishment');
                    var Fund_trusteefee = $(this).attr('Fund_trusteefee');
                    var Fund_trustee = $(this).attr('Fund_trustee');
                    var Fund_type = $(this).attr('Fund_type');
                    var Fund_manager = $(this).attr('Fund_manager');
                    var Fund_objective = $(this).attr('Fund_objective');
                    var Fund_benmark = $(this).attr('Fund_benmark');
                    var Fund_scope = $(this).children('Fund_scope').text();
                    var Fund_riskreturn = $(this).attr('Fund_riskreturn');
                    var Fund_endtime = $(this).attr('Fund_endtime');
                    var Fund_riskmanagement = $(this).attr('Fund_riskmanagement');
                    var Fund_issuedate = $(this).attr('Fund_issuedate');
                    var Fund_customertyp = $(this).attr('Fund_customertyp');
                    var Fund_administration = $(this).attr('Fund_administration');
                    var Fund_subscription = $(this).attr('Fund_subscription');
                    var Fund_management = $(this).attr('Fund_management');
                    var Fund_sp = $(this).attr('Fund_sp');
                    var Fund_IP = $(this).attr('Fund_IP');
                    /**if(Fund_IP.split(';')[2] == null){
						var result1 = Fund_IP.split(';')[0];
						var result2 = Fund_IP.split(';')[1];
					}else{
						var result1 = Fund_IP.split(';')[0]+"-"+Fund_IP.split(';')[1];
						var result2 = Fund_IP.split(';')[2];
					}*/
                    if (Fund_IP.split(';')[1] == null) {
                        var result1 = Fund_IP;
                    } else {
                        var result1 = Fund_IP.split(';')[0] + "-" + Fund_IP.split(';')[1];
                    }
                    var result2 = Fund_sp;
                    $("#Fund_qcode").html("<img src='/images/scantheqrcode_popover@2x.png' class='bg' /><img src='/images/fund/" + Fund_qcode + "' class='erweima' /><p>微信扫码轻松购</p>");
                    $("#Fund_currency").html(Fund_currency + "计价产品");
                    $("#Fund_investtype").html(Fund_investtype);
                    $("#Fund_risklevel").html(Fund_risklevel);
                    $("#toDate").html(Fund_eatablishment);
                    $("#Fund_IP").html(result1);
                    $("#qyms").html(result2);
                    $("#Fund_jjdm").html(Fund_code);
                    $("#Fund_jjjc").html(shortname);
                    $("#Fund_fdmc").html(Fund_name);
                    $("#Fund_jjtzlx").html(Fund_investtype);
                    $("#Fund_jjgy").html(Fund_desc);
                    $("#Fund_jjfxbz").html(Fund_currency);
                    $("#Fund_tgfl").html(Fund_trusteefee);
                    $("#Fund_jjlx").html(Fund_type);
                    $("#Fund_jjjl").html(Fund_manager);
                    $("#Fund_tzmb").html(Fund_objective);
                    $("#Fund_jjtgr").html(Fund_trustee);
                    $("#Fund_fxdj").html(Fund_risklevel);
                    $("#Fund_tzfw").html(Fund_scope);
                    $("#Fund_fxsytz").html(Fund_riskreturn);
                    $("#Fund_clrq").html(Fund_eatablishment);
                    $("#Fund_jsrq").html(Fund_endtime);
                    $("#Fund_tzfxgl").html(Fund_riskmanagement);
                    $("#Fund_fxrq").html(Fund_issuedate);
                    $("#Fund_sykhlx").html(Fund_customertyp.split(',').join(' '));
                    $("#Fund_glf").html(Fund_administration);
                    $("#Fund_rgfy").html(Fund_subscription);
                    $("#Fund_jjglr").html(Fund_management);
                    $("#Fund_yjbjjz").html(Fund_benmark);
                }
            });
        });
    }

    function initnetvalue() {
        $.get('/images/net_value.xml', function (data) {
            var s = "";
            var gpSum = 0, hhSum = 0, zqSum = 0, qdSum = 0, hbSum = 0;
            var objName = "", bgColor = "";
            $(data).find('Fund').each(function (i) {
                var fundCode = $(this).children('Fund-Code').text();
                var fundName = $(this).children('Fund-Name').text();

                if (fundCode === "370010") {
                    if (currentFundName === fundName) {

                    }
                }

                if ((fundName !== "摩根货币B" && fundCode === currentFundCode) ||
                    (currentFundCode === "370010B" && fundName === "摩根货币B" && currentFundName==="摩根货币B")) {
                    console.log("进来了");
                    //if((fundName=="上投货币A"&&fundCode == "370010") || (currentFundCode=="370010B" && fundName=="上投货币B")){
                    fundDate = $(this).children('Fund-Date').text();
                    fundToday = new Date(fundDate.split("-")[0], fundDate.split("-")[1] - 1, fundDate.split("-")[2]);
                    var fundType = getFundType($(this).children('Fund-Type').text());
                    var totalNAV = $(this).children('Total-Net-Value').text();
                    var fundStatus = $(this).children('Fund-State').text();
                    var oneDay = $(this).children('Today-Waver').text();
                    var oneMonth = $(this).children('Lately30-Waver').text();
                    var oneSeason = $(this).children('Lately120-Waver').text();
                    var halfYear = $(this).children('Lately180-Waver').text();
                    var oneYear = $(this).children('Lately360-Waver').text();
                    var threeYear = $(this).children('Lately1080-Waver').text();
                    var fiveYear = $(this).children('Lately1800-Waver').text();//五年以来
                    var recentYear = $(this).children('StartYear-To-Now').text();//今年以来
                    var allYear = $(this).children('Issue-To-Today').text();//成立以来
                    var preMyriad = $(this).children('PreMyriad-Yield').text();//每万份收益

                    var oneWeek = $(this).children('Lately7-Waver').text();//7日年化、最近一周
                    var netValue = $(this).children('Net-Value').text();//单位净值
                    $("#mwfsy").html(preMyriad);//每万份收益

                    // if (fundStatus == "暂停交易") {
                    //     $("#goumai").empty();
                    //     $("#goumai").html("<div class='buy_btn fl' >暂停交易</div>");
                    // }

                    $("#fundDate").html(fundDate);
                    $("#fundDate1").html(fundDate);
                    $("#fundType").html(fundType);
                    $("#netValue").html(netValue);
                    $("#totalNAV").html(totalNAV);
                    $("#fundStatus").html(fundStatus);
                    $("#oneDay").html(oneDay);
                    $("#oneDay").addClass(getRiseFallStyle(oneDay));
                    $("#oneWeek").html(oneWeek);
                    $("#oneWeek").addClass(getRiseFallStyle(oneWeek));
                    $("#oneMonth").html(oneMonth);
                    $("#oneMonth").addClass(getRiseFallStyle(oneMonth));
                    $("#oneSeason").html(oneSeason);
                    $("#oneSeason").addClass(getRiseFallStyle(oneSeason));
                    $("#halfYear").html(halfYear);
                    $("#halfYear").addClass(getRiseFallStyle(halfYear));
                    $("#oneYear").html(oneYear);
                    $("#oneYear").addClass(getRiseFallStyle(oneYear));
                    $("#oneYear1").html(oneYear);
                    $("#oneYear1").addClass(getRiseFallStyle(oneYear));
                    $("#recentYear").html(recentYear);
                    $("#recentYear").addClass(getRiseFallStyle(recentYear));
                    $("#recentYear1").html(recentYear);
                    $("#recentYear1").addClass(getRiseFallStyle(recentYear));
                    $("#threeYear").html(threeYear);
                    $("#threeYear").addClass(getRiseFallStyle(threeYear));
                    $("#allYear").html(allYear);
                    $("#allYear").addClass(getRiseFallStyle(allYear));
                    $("#allYear1").html(allYear);
                    $("#allYear1").addClass(getRiseFallStyle(allYear));

                    $("#qrnhsy").html(oneWeek);
                    var jjjz = "<td>" + fundName + "</td>"
                        + "<td class='" + getRiseFallStyle(oneWeek) + "'>" + oneWeek + "</td>"
                        + "<td class='" + getRiseFallStyle(oneMonth) + "'>" + oneMonth + "</td>"
                        + "<td class='" + getRiseFallStyle(oneSeason) + "'>" + oneSeason + "</td>"
                        + "<td class='" + getRiseFallStyle(oneYear) + "'>" + oneYear + "</td>"
                        + "<td class='" + getRiseFallStyle(threeYear) + "'>" + threeYear + "</td>"
                        + "<td class='" + getRiseFallStyle(fiveYear) + "'>" + fiveYear + "</td>"
                        + "<td class='" + getRiseFallStyle(recentYear) + "'>" + recentYear + "</td>"
                        + "<td class='" + getRiseFallStyle(allYear) + "'>" + allYear + "</td>";
                    $("#jjjingzhi").html(jjjz);

                    if ((currentFundCode == '370016') || (currentFundCode == '378006') || (currentFundCode == '378546')) {
                        getData(6);
                    } else {
                        getData(2);
                    }

                }
            });
        });
    }

    //旗下基金列表导航
    function productNavShow() {
        $('#productNav ul .contactPublic').click(function () {
            if (!$(this).hasClass('active')) {
                $(this).addClass('active');
                $(this).parent().find('.tab4_Con1_mid').show();
            } else {
                $(this).removeClass('active');
                $(this).parent().find('.tab4_Con1_mid').hide();
            }
        })
    }

    function Product_rightNavConShow() {
        $('.rightCon_nav3_right ul li').each(function (i) {
            $(this).mouseover(function () {
                $('.rightCon_tab4 .rightCon_nav3 .rightCon_nav3_left').hide();
                $('.rightCon_tab4 .rightCon_nav3 .rightCon_nav3_left').eq(i).show();
                $('.rightCon_nav3_right ul li').removeClass('active');
                $(this).addClass('active');
            })
        })
    }

    function goTopEx() {
        var obj = document.getElementById("goTopBtn");

        function getScrollTop() {
            return document.documentElement.scrollTop || document.body.scrollTop;
        }

        function setScrollTop(value) {
            document.documentElement.scrollTop = value;
            document.body.scrollTop = value;
        }

    }

    return {
        init: init
    }

})($);

function tab(theTab, Num) {
    if (theTab.className == "current") {
        return;
    }
    var thisTab = theTab.parentNode.id;
    var num = document.getElementById(thisTab).getElementsByTagName('span');
    for (var i = 0; i < num.length; i++) {
        if (i == Num) {
            theTab.className = "current";
            document.getElementById(thisTab + "_" + i).style.display = "block";
        } else {
            num[i].className = "";
            document.getElementById(thisTab + "_" + i).style.display = "none";
        }
    }
}

function getData(t) {
    for (var i = 1; i <= 7; i++) $("#sy" + i).removeClass();
    $("#sy" + t).addClass("active");
    if (t == 1) {//近一周
        var jyz = getJYZ();
        $("#startdate").val(jyz);
        $("#enddate").val(fundDate);
        var sylink = APPHostUrl + "/fund/pricesearch.do?op=search&name=&code=" + currentFundCode + "&bdate=" + jyz + "&edate=" + fundDate + "&type=3&iframe=true";
        var jzlink = APPHostUrl + "/fund/pricesearch.do?op=search&name=&code=" + currentFundCode + "&bdate=" + jyz + "&edate=" + fundDate + "&type=3&iframe=true&iframetype=netvalue";
        $("#syliframe").attr("src", sylink);
        $("#jziframe").attr("src", jzlink);
    } else if (t == 2) {//近一月
        var jyy = getJYY();
        $("#startdate").val(jyy);
        $("#enddate").val(fundDate);
        var sylink = APPHostUrl + "/fund/pricesearch.do?op=search&name=&code=" + currentFundCode + "&bdate=" + jyy + "&edate=" + fundDate + "&type=3&iframe=true";
        var jzlink = APPHostUrl + "/fund/pricesearch.do?op=search&name=&code=" + currentFundCode + "&bdate=" + jyy + "&edate=" + fundDate + "&type=3&iframe=true&iframetype=netvalue";
        $("#syliframe").attr("src", sylink);
        $("#jziframe").attr("src", jzlink);
    } else if (t == 3) {//近一季
        $("#startdate").val(getJYJ());
        $("#enddate").val(fundDate);
        var sylink = APPHostUrl + "/fund/pricesearch.do?op=search&name=&code=" + currentFundCode + "&bdate=" + getJYJ() + "&edate=" + fundDate + "&type=3&iframe=true";
        var jzlink = APPHostUrl + "/fund/pricesearch.do?op=search&name=&code=" + currentFundCode + "&bdate=" + getJYJ() + "&edate=" + fundDate + "&type=3&iframe=true&iframetype=netvalue";
        $("#syliframe").attr("src", sylink);
        $("#jziframe").attr("src", jzlink);
    } else if (t == 4) {//近一年
        $("#startdate").val(getJYN());
        $("#enddate").val(fundDate);
        var sylink = APPHostUrl + "/fund/pricesearch.do?op=search&name=&code=" + currentFundCode + "&bdate=" + getJYN() + "&edate=" + fundDate + "&type=3&iframe=true";
        var jzlink = APPHostUrl + "/fund/pricesearch.do?op=search&name=&code=" + currentFundCode + "&bdate=" + getJYN() + "&edate=" + fundDate + "&type=3&iframe=true&iframetype=netvalue";
        $("#syliframe").attr("src", sylink);
        $("#jziframe").attr("src", jzlink);
    } else if (t == 5) {//近三年
        $("#startdate").val(getJSN());
        $("#enddate").val(fundDate);
        var sylink = APPHostUrl + "/fund/pricesearch.do?op=search&name=&code=" + currentFundCode + "&bdate=" + getJSN() + "&edate=" + fundDate + "&type=3&iframe=true";
        var jzlink = APPHostUrl + "/fund/pricesearch.do?op=search&name=&code=" + currentFundCode + "&bdate=" + getJSN() + "&edate=" + fundDate + "&type=3&iframe=true&iframetype=netvalue";
        $("#syliframe").attr("src", sylink);
        $("#jziframe").attr("src", jzlink);
    } else if (t == 6) {//今年以来
        $("#startdate").val(getJNYL());
        $("#enddate").val(fundDate);
        var sylink = APPHostUrl + "/fund/pricesearch.do?op=search&name=&code=" + currentFundCode + "&bdate=" + getJNYL() + "&edate=" + fundDate + "&type=3&iframe=true";
        var jzlink = APPHostUrl + "/fund/pricesearch.do?op=search&name=&code=" + currentFundCode + "&bdate=" + getJNYL() + "&edate=" + fundDate + "&type=3&iframe=true&iframetype=netvalue";
        $("#syliframe").attr("src", sylink);
        $("#jziframe").attr("src", jzlink);
    } else if (t == 7) {//成立至今
        $("#startdate").val(getLastDay(clrq));
        $("#enddate").val(fundDate);
        var sylink = APPHostUrl + "/fund/pricesearch.do?op=search&name=&code=" + currentFundCode + "&bdate=" + getLastDay(clrq) + "&edate=" + fundDate + "&type=3&iframe=true";
        var jzlink = APPHostUrl + "/fund/pricesearch.do?op=search&name=&code=" + currentFundCode + "&bdate=" + getLastDay(clrq) + "&edate=" + fundDate + "&type=3&iframe=true&iframetype=netvalue";
        $("#syliframe").attr("src", sylink);
        $("#jziframe").attr("src", jzlink);
    } else if (t == 8) {//自定义区间
        var sylink = APPHostUrl + "/fund/pricesearch.do?op=search&name=&code=" + currentFundCode + "&bdate=" + $("#startdate").val() + "&edate=" + $("#enddate").val() + "&type=3&iframe=true";
        var jzlink = APPHostUrl + "/fund/pricesearch.do?op=search&name=&code=" + currentFundCode + "&bdate=" + $("#startdate").val() + "&edate=" + $("#enddate").val() + "&type=3&iframe=true&iframetype=netvalue";
        $("#syliframe").attr("src", sylink);
        $("#jziframe").attr("src", jzlink);
    }
}

function formateDate(str) {
    year = str.getFullYear();
    month = str.getMonth() + 1;
    date = str.getDate();
    if (month <= 9)
        month = "0" + month;
    if (date <= 9)
        date = "0" + date;
    var res = year + '-' + month + '-' + date;
    return res;
}

//近一周的日期
function getJYZ() {
    var today = new Date(fundToday);
    today.setDate(today.getDate() - 7);
    if (today.getDay() == 0) today.setDate(today.getDate() - 2);
    if (today.getDay() == 6) today.setDate(today.getDate() - 1);
    var nowDate = formateDate(today);
    return nowDate < getLastDay(clrq) ? getLastDay(clrq) : nowDate;
}

//近一月的日期
function getJYY() {
    var today = new Date(fundToday);
    today.setMonth(today.getMonth() - 1);
    if (today.getDay() == 0) today.setDate(today.getDate() - 2);
    if (today.getDay() == 6) today.setDate(today.getDate() - 1);
    var nowDate = formateDate(today);
    return nowDate < getLastDay(clrq) ? getLastDay(clrq) : nowDate;
}

//得到近一季的日期
function getJYJ() {
    var today = new Date(fundToday);
    today.setMonth(today.getMonth() - 3);
    if (today.getDay() == 0) today.setDate(today.getDate() - 2);
    if (today.getDay() == 6) today.setDate(today.getDate() - 1);
    var nowDate = formateDate(today);
    return nowDate < getLastDay(clrq) ? getLastDay(clrq) : nowDate;
}

//得到近一年的日期
function getJYN() {
    var today = new Date(fundToday);
    today.setFullYear(today.getFullYear() - 1);
    if (today.getDay() == 0) today.setDate(today.getDate() - 2);
    if (today.getDay() == 6) today.setDate(today.getDate() - 1);
    var nowDate = formateDate(today);
    return nowDate < getLastDay(clrq) ? getLastDay(clrq) : nowDate;
}

//得到近三年的日期
function getJSN() {
    var today = new Date(fundToday);
    today.setFullYear(today.getFullYear() - 3);
    if (today.getDay() == 0) today.setDate(today.getDate() - 2);
    if (today.getDay() == 6) today.setDate(today.getDate() - 1);
    var nowDate = formateDate(today);
    return nowDate < getLastDay(clrq) ? getLastDay(clrq) : nowDate;
}

//得到去年12月31日
function getJNYL() {
    var today = new Date(fundToday);
    year = today.getFullYear() - 1;
    var nowDate = year + '-12-31';
    return nowDate;
}

function getToday() {
    var today = fundToday;
    return formateDate(today);
}

//基金比较链接
function compare() {
    $("#fundCode").val(encodeURI(currentFundCode));
    $("#fundName").val(encodeURI(currentFundName));
    $("#cform").attr("action", "https://myspace.51fund.com/myspace/fund/compare.jsp");
    $("#cform").submit();
}

function getLastDay(day) {
    var dayArr = String(day).split("-");
    var date = new Date(dayArr[0], dayArr[1] - 1, dayArr[2]);
    date.setDate(date.getDate() - 1);
    var y = String(date.getFullYear()), m = String(date.getMonth() + 1), d = String(date.getDate());
    m = m.length == 1 ? '0' + m : m;
    d = d.length == 1 ? '0' + d : d;
    return y + '-' + m + '-' + d;
}

$(document).ready(function () {
    JS51found.main.init();
})

///////////购物车add20120427
function addCart() {
    $(function () {
        $.blockUI({
            message: $('#my_cart'),
            css: {
                top: ($(window).height() - $("#my_cart").height()) / 2 + 'px',
                left: ($(window).width() - $("#my_cart").width()) / 2 + 'px',
                width: $("#my_cart").width(),
                border: '0',
                textAlign: 'left',
                cursor: null
            }
        });
        $("#my_cart span.close,#balance,#continue").bind('click', function () {
            $.unblockUI();
        });
    });
}

function fillZero(number, digits) {
    number = String(number);
    var length = number.length;
    if (number.length < digits) {
        for (var i = 0; i < digits - length; i++) {
            number = "0" + number;
        }
    }
    return number;
}

function showCart(fundcode, businflag, type) {
    var balance = 1000;
    if (type == 1 && $("#balancetxt").val() == "") {
        alert("请输入金额");
        $("#balancetxt").focus();
        balance = $('#balancetxt').val();
        return;
    }
    var tmpurl = 'https://etrade.51fund.com/etrading/shoppingcart/shopping.do?function=addShoppingCart&version=1.0&source=web&businflag=' + businflag + '&sharetype=A&fundcode=' + fundcode + '&balance=' + balance;
    <!--alert(tmpurl);-->
    <!--alert('fundcode='+fundcode);-->
    <!--alert('fundcode11='+fillZero(fundcode,6)); -->
    $('#my_shoppingCart').attr('src', 'https://etrade.51fund.com/etrading/shoppingcart/shopping.do?function=addShoppingCart&version=1.0&source=web&businflag=' + businflag + '&sharetype=A&fundcode=' + fundcode + '&balance=' + balance);
    addCart();
}

/**
 * @param   d the delimiter
 * @param   p the pattern of your date
 * @author  meizz
 * @author  kimsoft add w+ pattern
 */
Date.prototype.format = function (style) {
    var o = {
        "M+": this.getMonth() + 1, //month
        "d+": this.getDate(),      //day
        "h+": this.getHours(),     //hour
        "m+": this.getMinutes(),   //minute
        "s+": this.getSeconds(),   //second
        "w+": "\u65e5\u4e00\u4e8c\u4e09\u56db\u4e94\u516d".charAt(this.getDay()),   //week
        "q+": Math.floor((this.getMonth() + 3) / 3),  //quarter
        "S": this.getMilliseconds() //millisecond
    }
    if (/(y+)/.test(style)) {
        style = style.replace(RegExp.$1, (this.getFullYear() + "").substr(4 - RegExp.$1.length));
    }
    for (var k in o) {
        if (new RegExp("(" + k + ")").test(style)) {
            style = style.replace(RegExp.$1, RegExp.$1.length == 1 ? o[k] : ("00" + o[k]).substr(("" + o[k]).length));
        }
    }
    return style;
};

/**
 * @param d the delimiter
 * @param p the pattern of your date
 * @rebuilder kimsoft
 * @version build 2006.12.15
 */
String.prototype.toDate = function (delimiter, pattern) {
    delimiter = delimiter || "-";
    pattern = pattern || "ymd";
    var a = this.split(delimiter);
    var y = parseInt(a[pattern.indexOf("y")], 10);
    //remember to change this next century ;)
    if (y.toString().length <= 2) y += 2000;
    if (isNaN(y)) y = new Date().getFullYear();
    var m = parseInt(a[pattern.indexOf("m")], 10) - 1;
    var d = parseInt(a[pattern.indexOf("d")], 10);
    if (isNaN(d)) d = 1;
    return new Date(y, m, d);
};

//-->