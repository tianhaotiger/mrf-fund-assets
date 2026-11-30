/*
1 获取运营推广卡片信息接口
HTTP: http://localhost/thfund/operating/cardInfo/api/{postion}

请求类型：GET

请求参数
@param position
MainPage:首页
Fundlist：全部基金
MarcoRecomend：宏观推荐
*/
function requestOperatingCardInfoApi(position) {
    var urlString = "thfund/operating/cardInfo/api/" + position;
    jQuery.ajax({
        url: urlString,
        type: "GET",
        success: function (data) {
            jQuery('.hg_recommendation_box').show();
            if (data.retCode == 0) {
                handleOperatingCardInfoApi(data.cardInfos, position);
            }
        }
    });
    //     function GetQueryString(name)
    // {   
    //      var reg = new RegExp("(^|&)"+ name +"=([^&]*)(&|$)");
    //      var r = window.location.host.substr(1).match(reg);
    //     //  console.log(r);
    //     //  console.log(reg);


    //      if(r!=null)return  unescape(r[2]); return null;    
    // }   
    //     var zhujiming = GetQueryString(host)
    //     console.log(zhuiming);

}

/*
8 获取热门/主动权益基金推荐接口

HTTP: http://localhost/thfund/fundList/hotRecom/api/{positon}

请求类型：GET
@param position 
Mainpage:首热门
InitiativeBenefit：主动权益推荐
FixedIncomme:固收专区
*/
function requestFundListRecommandApi(position) {
    reqUrl = "/thfund/fundList/hotRecom/api/" + position;
    jQuery.ajax({
        url: reqUrl,
        type: "get",
        async: false,
        success: function (data) {
            jQuery('.thfund-fund-table-wrapper').show();
            if (data.retCode == 0) {
                handleFundListRecommandApi(data.fundListInfos, position);
            }
        }
    });
}

/*
2 获取基金类型列表接口
HTTP: http://localhost/thfund/fundtype/api

请求类型：GET

请求参数
无
*/
function requestFundTypeListApi() {
    reqUrl = "/thfund/fundtype/api";
    jQuery.ajax({
        url: reqUrl,
        type: "get",
        success: function (data) {
            jQuery('.thfund-fund-table-wrapper').show();
            if (data.retCode == 0) {
                handleFundTypeListApi(data.fundTypeInfos);
            }
        }
    });
}


function requestFundListTypeSeachApi(type) {
    reqUrl = '/thfund/fundlist/api?limit=any_limit&type=' + type;
    jQuery.ajax({
        url: reqUrl,
        type: "get",
        success: function (data) {
            jQuery('.thfund-fund-table-wrapper').show();
            handleFundListTypeSeachApi(data, type);
        }
    });
}






var fundListSelectionType = 'hot';
var fundListDic = {};
var selectionFundList = [];
var fundTypeList = [];

function handleOperatingCardInfoApi(data, position) {
    if (data.length == 0 || !position) {
        return;
    }

    switch (position) {
        case 'MainPage':
            handleMainPageCardInfoHtml(data);
            break;
        case 'MarcoRecomend':
            handleMarcoRecomendFundHtml(data);
            break;
        case 'Fundlist': //全部基金卡片运营位
            handleFundListCardInfoHtml(data);
            break;
        default:
            break;
    }
}



function handleFundListTypeSeachApi(data, type) {
    if (data.length == 0) {
        fundListDic[type] = [];
    } else
        fundListDic[type] = data;

    selectionFundList = fundListDic[type];

    handleFundListTypeSeachHtml();
}

function handleFundTypeListApi(data) {
    if (data.length == 0) {
        return;
    }
    fundTypeList = data;
    handleFundTypeListHtml(data);
}

function refreshFundListWithType(type) {

    fundListSelectionType = type;

    if (type == 'hot') {
        if (fundListDic['hot']) {
            selectionFundList = fundListDic['hot'];
            //刷新UI
            handleFundListTypeSeachHtml();
        } else {
            requestFundListRecommandApi('Mainpage');
        }
    } else {
        if (fundListDic[type]) {
            selectionFundList = fundListDic[type];
            //刷新UI
            handleFundListTypeSeachHtml();
        } else {
            requestFundListTypeSeachApi(type);
        }
    }

}

function getRecommendCardBackgroudStyle(bgImageUrl, bgColor) {
    var backgroundStype = '';
    if (bgImageUrl && bgImageUrl != '') {
        backgroundStype = 'background:url(' + bgImageUrl + ') 100%; background-size:cover;';
    } else if (bgColor && bgColor != '') {
        backgroundStype = 'background:' + bgColor;
    }
    return backgroundStype;
}

//基金推荐
function handleFundListRecommandApi(data, position) {

    if (!data || !position) {
        fundListDic['hot'] = [];
        return;
    }

    switch (position) {
        case "Mainpage":
            {
                selectionFundList = [];
                for (var i = 0; i < data.length; i++) {
                    var fundInfo = data[i];

                    var transferFundInfo = {};
                    transferFundInfo["今年以来涨幅"] = fundInfo.thisYearInc;
                    transferFundInfo["成立以来"] = fundInfo.setupInc;
                    transferFundInfo["历史涨幅"] = fundInfo.annualYeildFound;
                    transferFundInfo["最新净值"] = fundInfo.netValue;
                    transferFundInfo["累计净值"] = fundInfo.totalNetValue;
                    transferFundInfo["近1月涨幅"] = fundInfo.monthInc;
                    transferFundInfo["近3月涨幅"] = fundInfo.seasonInc;
                    transferFundInfo["近6月涨幅"] = fundInfo.halfInc;
                    transferFundInfo["近1年涨幅"] = fundInfo.yearInc;
                    transferFundInfo["近3年涨幅"] = fundInfo["3yearInc"];
                    transferFundInfo["日涨幅"] = fundInfo.dayInc;
                    transferFundInfo["万份收益"] = fundInfo.incomeUnit;
                    transferFundInfo["七日年化收益"] = fundInfo.incomeRatio;
                    transferFundInfo["定投状态"] = fundInfo.dingtou_status;
                    transferFundInfo["购买状态"] = fundInfo.buy_status;
                    transferFundInfo["date"] = fundInfo.transactionDate;
                    transferFundInfo["基金类型"] = fundInfo.fundCategoryId;
                    transferFundInfo["fundIsCurrency"] = fundInfo["fundIsCurrency"];
                    transferFundInfo["基金名称"] = fundInfo.fundName;
                    transferFundInfo["基金代码"] = fundInfo.fundCode;
                    transferFundInfo["tdd_id"] = fundInfo.tdd_id;
                    transferFundInfo["基金标签"] = fundInfo.fund_tag;
                    transferFundInfo["fundIsHk"] = fundInfo.fundIsHk;
                    transferFundInfo["ipoStartDate"] = fundInfo.ipoStartDate;
                    transferFundInfo["ipoEndDate"] = fundInfo.ipoEndDate;
                    transferFundInfo["basicFundStatus"] = fundInfo.basicFundStatus;
                    transferFundInfo["block_status"] = fundInfo.block_status;
                    transferFundInfo["newFundStatus"] = fundInfo.newFundStatus;
                    transferFundInfo["fundIsNew"] = fundInfo.fundIsNew;
                    transferFundInfo["incomeUnitTips"] = fundInfo.incomeUnitTips;
                    transferFundInfo["netValueClass"] = fundInfo.netValueClass;
                    transferFundInfo["totalNetValueClass"] = fundInfo.totalNetValueClass;
                    transferFundInfo["oneDayClass"] = fundInfo.oneDayClass;
                    transferFundInfo["oneYearClass"] = fundInfo.oneYearClass;
                    transferFundInfo["setupIncClass"] = fundInfo.setupIncClass;
                    transferFundInfo["incomeRatioClass"] = fundInfo.incomeRatioClass;
                    transferFundInfo["incomeUnitClass"] = fundInfo.incomeUnitClass;
                    selectionFundList.push(transferFundInfo);
                }

                fundListDic['hot'] = selectionFundList;
                handleFundListTypeSeachHtml();
                handleFundTypeListHtml(fundTypeList);
            }
            break;
        default:
            break;
    }
}

/*
type {
    thisYearInc '今年以来涨幅'
    setupInc '成立以来'
    annualYeildFound '历史涨幅'
    netValue '最新净值'
    totalNetValue '累计净值'
    monthInc '近1月涨幅'
    seasonInc '近3月涨幅'
    halfInc '近6月涨幅'
    yearInc '近1年涨幅'
    3yearInc '近3年涨幅'
    dayInc '日涨幅'
    incomeUnit '万份收益'
    incomeRatio '七日年化收益'
}
*/
function handleFundListSortBy(type, isAsending) {

    var ttype = type;

    switch (type) {
        case "thisYearInc":
            ttype = '今年以来涨幅';
            break;
        case "setupInc":
            ttype = '成立以来';
            break;
        case "annualYeildFound":
            ttype = '历史涨幅';
            break;
        case "netValue":
            ttype = '最新净值';
            break;
        case "totalNetValue":
            ttype = '累计净值';
            break;
        case "monthInc":
            ttype = '近1月涨幅';
            break;
        case "seasonInc":
            ttype = '近3月涨幅';
            break;
        case "halfInc":
            ttype = '近6月涨幅';
            break;
        case "yearInc":
            ttype = '近1年涨幅';
            break;
        case "3yearInc":
            ttype = '近3年涨幅';
            break;
        case "dayInc":
            ttype = '日涨幅';
            break;
        case "incomeUnit":
            ttype = '万份收益';
            break;
        case "incomeRatio":
            ttype = '七日年化收益';
            break;
        default:
            break;
    }

    function compare(value1, value2) {
        if (!isAsending) {
            return (value2[ttype] != null ? value2[ttype].replace('%', '') : value2[ttype]) - (value1[ttype] != null ? value1[ttype].replace('%', '') : value1[ttype]);
        } else {
            return (value1[ttype] != null ? value1[ttype].replace('%', '') : value1[ttype]) - (value2[ttype] != null ? value2[ttype].replace('%', '') : value2[ttype]);
            // return value1[ttype].replace('%', '') - value2[ttype].replace('%', '');
        }
    }

    selectionFundList.sort(compare);

    handleFundListTypeSeachHtml();

}


var drag = function (obj) {

    obj.bind("mousedown", start);

    var startx = 0;
    function start(event) {

        if (event.button == 0) {//判断是否点击鼠标左键  
            gapX = event.clientX;
            startx = obj.scrollLeft();  // scroll的初始位置

            //movemove事件必须绑定到$(document)上，鼠标移动是在整个屏幕上的  
            jQuery(document).bind("mousemove", move);
            //此处的$(document)可以改为obj  
            jQuery(document).bind("mouseup", stop);
        }
        return false;//阻止默认事件或冒泡  
    }
    function move(event) {
        var left = event.clientX - gapX; // 鼠标移动的相对距离
        obj.scrollLeft(startx - left);

        return false;//阻止默认事件或冒泡  
    }
    function stop() {
        //解绑定，这一步很必要，前面有解释  
        jQuery(document).unbind("mousemove", move);
        jQuery(document).unbind("mouseup", stop);
    }
}



function handleMainPageCardInfoHtml(data) {

    var price_box_html = '';
    for (var i = 0; i < data.length; i++) {
        if (i > 5) {
          break;
        }
        var cardInfo = data[i];
        var bgImageUrl = cardInfo.bg_img_url;
        var bgColor = cardInfo.bg_color;
        var backgroundStype = getRecommendCardBackgroudStyle(bgImageUrl, bgColor);
        switch (cardInfo.cardType) {
            case "pic_text":
                price_box_html += handlePictureTextCardInfoHtml(cardInfo.richTxtInfo, backgroundStype, data.length);
                break;
            case "pic":
                price_box_html += handlePictureCardInfoHtml(cardInfo.imageInfo, bgImageUrl);
                break;
            case "fund":
                price_box_html += handleFunctionRecomCardInfoHtml(cardInfo.fundInfo, backgroundStype);
                break;
            default://错误异常

                break;

        }

    }




    jQuery('.picList').html(price_box_html);
    if (data.length > 3 && data.length < 5) {
        // var wid =1200;
        jQuery('.op-price-box').css({ "width": "292px" });
        jQuery('.dist-box').css({ "display": "none" })
    } else if (data.length > 4) {
        jQuery('.op-price-box').css({ "width": "292px" });
        jQuery('.dist-box').css({ "display": "block" })
    }
    else if (data.length == 3) {
        jQuery('.op-price-box').css({ "width": "397px" }).addClass('scale-big');
        jQuery('.dist-box').css({ "display": "none" })
    } else {
        jQuery('.op-price-box').css({ "width": "608px" }).addClass('scale-big');
        jQuery('.dist-box').css({ "display": "none" })
    }


    jQuery(".picScroll-left").slide({
        // titCell: ".hd ul",
        mainCell: ".bd ul",
        autoPage: true,
        effect: "left",
        vis: 4,
        delayTime: 700,
        trigger: "click",
        scroll: 1
    });
    jQuery('.tempWrap').css({ "width": "1264px" })
    // jQuery('.picList').css({ "width": "1230px" })
    if (data.length > 4) {
        jQuery('.Operate-Promotion-box .prev, .Operate-Promotion-box .next').show();
    }

}

function handleFundListCardInfoHtml(data) {
    var price_box_html = '';
    for (var i = 0; i < data.length; i++) {
        if (i > 5) {
            break;
        }
        var cardInfo = data[i];
        var bgImageUrl = cardInfo.bg_img_url;
        var bgColor = cardInfo.bg_color;
        var backgroundStype = getRecommendCardBackgroudStyle(bgImageUrl, bgColor);
        switch (cardInfo.cardType) {
            case "pic_text":
                price_box_html += handleFLPictureTextCardInfoHtml(cardInfo.richTxtInfo, backgroundStype, data.length);
                break;
            case "pic":
                price_box_html += handlePictureCardInfoHtml(cardInfo.imageInfo, bgImageUrl);
                break;
            case "fund":
                price_box_html += handleFunctionRecomCardInfoHtml(cardInfo.fundInfo, backgroundStype);
                break;
            default://错误异常

                break;

        }
    }


    
    jQuery('.picList').html(price_box_html);

    jQuery('.dist-box').css({ "display": "none" })
    if (data.length >= 4) {
        jQuery('.op-price-box').css({ "width": "397px" });
        if (data.length > 4)
            jQuery('.dist-box').css({ "display": "block" })
    }else if (data.length == 3) {
        jQuery('.op-price-box').css({ "width": "397px" }).addClass('scale-big');
    }else {
        jQuery('.op-price-box').css({ "width": "608px" }).addClass('scale-big');
    }

    jQuery(".picScroll-left").slide({
        // titCell: ".hd ul",
        mainCell: ".bd ul",
        autoPage: true,
        effect: "left",
        vis: 3,
        delayTime: 700,
        trigger: "click",
        scroll: 1
    });

    jQuery('.tempWrap').css({ "width": "1264px"})
    // jQuery('.picList').css({ "width": "1540px" })
    // console.log(123);
    if (data.length > 3) {
        jQuery('.Operate-Promotion-box .prev, .Operate-Promotion-box .next').show();
    }
}

//首页 - 宏观推荐 UI布局
function handleMarcoRecomendFundHtml(data) {

    var validCardNum = 0;
    for (var i = 0; i < data.length; i++) {

        if (validCardNum > 2) { //超过3个有效卡片不显示
            break;
        }

        var cardInfo = data[i];
        var bgImageUrl = cardInfo.bg_img_url;
        var bgColor = cardInfo.bg_color;
        // var backgroundStype = getRecommendCardBackgroudStyle(bgImageUrl, bgColor);
        var backgroundStype = '';
        switch (cardInfo.cardType) {
            case "pic":
                handleMarcoRecomendPictureHtml(cardInfo.imageInfo, backgroundStype, validCardNum);
                validCardNum++;
                break;
            case "fund":
                // handleMarcoRecomendFondHtml(cardInfo.fundInfo, backgroundStype, validCardNum);
                thfund_handleMarcoRecomendFondHtml(cardInfo.fundInfo, backgroundStype, validCardNum);
                validCardNum++;
                break;
            default://错误异常

                break;

        }

    }
    if (data[0] && data[0].bg_img_url) {
        jQuery('.hg_recommendation_box').css({
            'background-image':'url('+data[0].bg_img_url+')',
        })
    }
}

//首页 - 旗下基金 - 基金类型 UI 布局
function handleFundTypeListHtml(data) {

    var hadHotRecommand = (fundListDic['hot'] != null && fundListDic['hot'].length != 0);

    // var typeListHtmlStr = hadHotRecommand ? "<div class='fund-type-item selected' id='hot'>热销基金</div>" : "" + '';
    var typeListHtmlStr = '';
    typeListHtmlStr += '<div class="bd">\
                            <div class="fund-type-selector" role="tablist">\
                            ';
    typeListHtmlStr += hadHotRecommand ? "<span><a class='fund-type-item selected' id='hot'>热销基金</a></span>" : "" + '';

    for (var i = 0; i < data.length; i++) {
        var typeInfo = data[i];
        typeListHtmlStr += '<span><a id=' + typeInfo.tid + ' class="fund-type-item" style="margin-left: 30px;margin-right: 30px;">' + typeInfo.name + '</a></span>';
    }
    // for (var i = 0; i < data.length; i++) {
    //     var typeInfo = data[i];
    //     typeListHtmlStr += '<span><a id=' + typeInfo.tid + ' class="fund-type-item" style="margin-left: 30px;margin-right: 30px;">' + typeInfo.name + '</a></span>';
    // }

    // typeListHtmlStr += '</ul>\
    //                 </div>\
    //                 <div class="fund-list-more-bg-left"></div>\
    //                 <div class="fund-list-more-bg-right"></div>\
    //                 <div class="fund-all-link"><img src="/sites/all/themes/thfund/images/all-fund.png">&nbsp;全部基金\
    //                 </div>';
    typeListHtmlStr += '</div>\
                    </div><span class="fund_types_more_btn">展开<span class="fund_types_more_btn_icon" style="position: absolute;left: 30px;top: 20px;"></span></span>';

    jQuery('.fund-type-list').html(typeListHtmlStr);
    if (!hadHotRecommand) {
      // var fund_type_selector_li_first = jQuery('.thfund-fund-table-wrapper .bd .fund-type-selector li:first');
      var fund_type_selector_li_first = jQuery('.thfund-fund-table-wrapper .bd .fund-type-selector span:first a');
      fund_type_selector_li_first.addClass('selected');
      var fund_type_selector_li_first_id = fund_type_selector_li_first.attr('id');
      if (fund_type_selector_li_first_id !== undefined) {
        refreshFundListWithType(fund_type_selector_li_first_id);
      }
      jQuery('.thfund-fund-table-wrapper .fund-type-list .bd').css({'left':'0px', 'width':'1057px'});
      jQuery('.thfund-fund-table-wrapper .fund-type-list .bd .fund-type-selector li').eq(0).css('margin-left', '0px');
      jQuery('.fund-list-more-bg-left').css('left','30px');
    }

    var fund_type_item_is_click_x, fund_type_item_is_click_y, fund_type_item_is_click;
    jQuery('.fund-type-item').mousedown(function (e) {
        fund_type_item_is_click_x = e.pageX;
        fund_type_item_is_click_y = e.pageY;
        fund_type_item_is_click = false;
    });
    jQuery('.fund-type-item').mouseup(function (e) {
        var new_fund_type_item_is_click_x = e.pageX;
        var new_fund_type_item_is_click_y = e.pageY;
        if (fund_type_item_is_click_x == new_fund_type_item_is_click_x && fund_type_item_is_click_y == new_fund_type_item_is_click_y) {
            fund_type_item_is_click = true;
        }
    });
    jQuery(".fund-type-item").bind("click", function (e) {
        if (fund_type_item_is_click) {
            jQuery('.thfund-fund-table-wrapper .operate-promotion .fund-type-item').removeClass('selected');
            jQuery(this).addClass('selected');
            refreshFundListWithType(e.target.id);
        }
    });

    jQuery(".fund-all-link").bind("click", function (e) {
        location.href = "/fundlist";
    });

    var objcSelecor = jQuery('.thfund-fund-table-wrapper .fund-type-selector');
    if (objcSelecor[0].scrollWidth <= objcSelecor.width()) {
        jQuery('.thfund-fund-table-wrapper .fund-list-more-bg-right').hide()
    } else {
        jQuery('.thfund-fund-table-wrapper .fund-list-more-bg-right').show()
    }

    jQuery('.thfund-fund-table-wrapper .fund-type-selector').scroll(function () {
        if (jQuery(this).scrollLeft() === 0) {
            jQuery('.thfund-fund-table-wrapper .fund-list-more-bg-left').hide()
        } else {
            jQuery('.thfund-fund-table-wrapper .fund-list-more-bg-left').show()
        }
        if (this.scrollWidth - jQuery(this).width() === jQuery(this).scrollLeft()) {
            jQuery('.thfund-fund-table-wrapper .fund-list-more-bg-right').hide()
        } else {
            jQuery('.thfund-fund-table-wrapper .fund-list-more-bg-right').show()
        }
    });

    var obj = jQuery(".fund-type-list .bd ul");
    drag(obj);//传入的必须是jQuery对象，否则不能调用jQuery的自定义函数 
    function thfund_get_fund_type_btn_br_index(){
      var fund_type_btn_offsettop = 0;
      var fund_type_btn_br_index = 0;
      jQuery('.fund-type-selector span').each(function(index){
        if(this.offsetTop > fund_type_btn_offsettop && index != 0){
          fund_type_btn_br_index = index;
          return false;
        }else{
          fund_type_btn_offsettop = this.offsetTop;
        }
      });
      return fund_type_btn_br_index;
    }
    function thfund_fund_type_btn_br_hide(start_index){
      if (start_index != 0) {
        jQuery('.fund-type-selector span').each(function(index){
          if (index >= start_index) {
            jQuery(this).hide();
          }
        });
      }
    }
  if (thfund_get_fund_type_btn_br_index() == 0) {
      jQuery('.fund_types_more_btn').hide();
    }
   thfund_fund_type_btn_br_hide(thfund_get_fund_type_btn_br_index());
   var click_count = 1;
   jQuery('.fund_types_more_btn').click(function(){
     if (click_count == 1) {
       jQuery('.fund-type-selector span').show();
       jQuery(this).html('收起<span class="fund_types_more_btn_icon"></span>');
       jQuery('.fund_types_more_btn_icon').css({'border-width':'0 4px 4px', 'border-color':'transparent transparent #CC2E33','position':'absolute','left':'30px','top':'20px'});
       click_count = 0;
     }else{
       thfund_fund_type_btn_br_hide(thfund_get_fund_type_btn_br_index());
       jQuery(this).html('展开<span class="fund_types_more_btn_icon"></span>');
       jQuery('.fund_types_more_btn_icon').css({'border-width':'4px 4px 0', 'border-color':'#CC2E33 transparent transparent','position':'absolute','left':'30px','top':'20px'});
       click_count = 1;
     }
   });
}

//首页-运营推广位卡片 - 图文类型 UI 布局
function handlePictureTextCardInfoHtml(richTxtInfo, backgroundStype, cardCount) {
    // icon不为空，跳转按钮不为空
    switch (cardCount) {
      case 1:
      case 2:
        // var descLength = 64;
        var descLength = richTxtInfo.product_icon_url == null ? 66 : 64;
        var titleLength = 27;
        break;
      case 3:
        // var descLength = 36;
        var descLength = richTxtInfo.product_icon_url == null ? 42 : 36;
        var titleLength = 17;
        break;
      default:
        // var descLength = 22;
        var descLength = richTxtInfo.product_icon_url == null ? 28 : 22;
        var titleLength = 12;
        break;
    }
    // if (richTxtInfo.product_icon_url == null) {
    //   descLength = descLength + 14;
    // }
    if (richTxtInfo.desc.length > descLength) {
      richTxtInfo.desc = richTxtInfo.desc.substr(0, descLength-1) + '...';
    }
    if (richTxtInfo.title.length > titleLength) {
      richTxtInfo.title = richTxtInfo.title.substr(0, titleLength-1) + '...';
    }

    if (richTxtInfo.product_icon_url !== null && richTxtInfo.more_btn_label !== false) {
        
        var price_box_html = '<li><div class="op-price-box" style="' + backgroundStype + '">\
                                    <a href="'+ (richTxtInfo.more_direct_url ? richTxtInfo.more_direct_url : '') + '">\
                                        <div class="op-fl-icon">\
                                            <img src="' + richTxtInfo.product_icon_url + '" alt="">\
                                        </div>\
                                        <div class="op-price-title font-familyCu">\
                                            <p>' + richTxtInfo.title + '</p>\
                                        </div>\
                                        <div class="op-price-content">\
                                            <div class="op-fr-text font-familyCu">\
                                                <p>' + richTxtInfo.desc + '</p>\
                                            </div>\
                                        </div>\
                                        <div class="fund-btm thfund-view-more"><span>' + richTxtInfo.more_btn_label + '</span>\
                                        </div>\
                                    </a>\
                                </div></li>';
        return price_box_html;
        // icon不为空，跳转按钮为空
    } else if (richTxtInfo.product_icon_url !== null && richTxtInfo.more_btn_label == false) {
        var price_box_html = '<li><div class="op-price-box" style="' + backgroundStype + '">\
                                    <a href="'+ (richTxtInfo.more_direct_url ? richTxtInfo.more_direct_url : '') + '">\
                                        <div class="op-fl-icon">\
                                            <img src="' + richTxtInfo.product_icon_url + '" alt="">\
                                        </div>\
                                        <div class="op-price-title font-familyCu">\
                                            <p>' + richTxtInfo.title + '</p>\
                                        </div>\
                                        <div class="op-price-content">\
                                            <div class="op-fr-text font-familyCu">\
                                                <p>' + richTxtInfo.desc + '</p>\
                                                </div>\
                                            </div>\
                                        <div class="fund-btm"><span>' + "" + '</span>\
                                        </div>\
                                    </a>\
                                </div></li>';
        return price_box_html;
        // icon为空，跳转按钮不为空
    } else if (richTxtInfo.product_icon_url == null && richTxtInfo.more_btn_label !== false) {
        var price_box_html = '<li><div class="op-price-box" style="' + backgroundStype + '">\
                                    <a href="'+ (richTxtInfo.more_direct_url ? richTxtInfo.more_direct_url : '') + '">\
                                        <div class="op-price-title font-familyCu"><p>' + richTxtInfo.title + '</p>\
                                        </div>\
                                        <div class="op-price-content">\
                                            <div class="op-fr-text font-familyCu"><p>' + richTxtInfo.desc + '</p>\
                                            </div>\
                                        </div>\
                                        <div class="fund-btm thfund-view-more">\
                                            <span> '+ richTxtInfo.more_btn_label + '</span>\
                                        </div>\
                                    </a>\
                                </div></li>';
        return price_box_html;

    } else {
        var price_box_html = '<li><div class="op-price-box" style="' + backgroundStype + '">\
                                    <a href="'+ (richTxtInfo.more_direct_url ? richTxtInfo.more_direct_url : '') + '">\
                                        <div class="op-price-title font-familyCu"><p>' + richTxtInfo.title + '</p>\
                                        </div>\
                                        <div class="op-price-content">\
                                            <div class="op-fr-text font-familyCu"><p>' + richTxtInfo.desc + '</p>\
                                            </div>\
                                        </div>\
                                        <div class="op-price-more1">\
                                            <span> '+ "" + '</span>\
                                        </div>\
                                    </a>\
                                </div></li>';
        return price_box_html;
    }

}

//全部基金-运营推广位卡片 - 图文类型 UI 布局
function handleFLPictureTextCardInfoHtml(richTxtInfo, backgroundStype, cardCount) {
    //和首页一致,所以直接调用首页函数
   return handlePictureTextCardInfoHtml(richTxtInfo, backgroundStype, cardCount)
}

// 首页 /全部基金 -运营推广位卡片 - 图片类型 UI布局
function handlePictureCardInfoHtml(imageInfo, bgImageUrl, bgColor) {
    var price_box_html = '<li>\
                                <div class="op-price-box">\
                                <a href="'+ (imageInfo.more_direct_url ? imageInfo.more_direct_url : "") + '">\
                                    <div class="op-price clearfix">\
                                        <img src="' + bgImageUrl + '" alt="">\
                                    </div>\
                                </a>\
                                </div>\
                        </li>';
    return price_box_html;
}

// 首页 /全部基金 -运营推广位卡片 - 基金类型 UI布局
function handleFunctionRecomCardInfoHtml(fundInfo, backgroundStype) {
    if (fundInfo.fundName.length > 11) {
        fundInfo.fundName = fundInfo.fundName.substr(0, 10) + '...';
    }
    if (fundInfo.fund_desc.length > 20) {
        console.log(fundInfo.fund_desc.length);
        fundInfo.fund_desc = fundInfo.fund_desc.substr(0, 19) + '...';
    }
    if ((fundInfo.fund_inc_rate_1 == '--' || fundInfo.fund_inc_rate_1 == "") && fundInfo.fund_inc_type_1 !== "") {
        var fundIncRate1 = '<p style="color:#666;">--</p>';
    } else {
        var fundIncRate1 = '<p style="color:' + (fundInfo.fund_inc_rate_change_1 == 0 ? '#cc2e33' : '#0d9509') + ';">' + fundInfo.fund_inc_rate_1 + '</p>';
    }
    var price_box_html = '<li><div class="op-price-box" style="' + backgroundStype + '">\
                                <a href="fundinfo/'+ fundInfo.fundCode + '">\
                                    <div class="fund-title"><p>' + fundInfo.fundName + '</p>\
                                    </div>\
                                    <div class="line">\
                                    </div>\
                                    <div class="fund-content">\
                                        <div class="fund-content-top"><p>' + fundInfo.fund_desc + '</p>\
                                        </div>\
                                        <div class="fund-content-cont">'+fundIncRate1+'</div>\
                                        <div class="fund-content-btm"><p><span>' + fundInfo.fund_inc_type_1 + '</span>(' + fundInfo.transation_date + ')</p>\
                                        </div>\
                                    </div>\
                                    <div class="fund-btm thfund-view-more"><span>了解更多</span>\
                                    </div>\
                                </a>\
                            </div></li>';
    return price_box_html;
}

//首页 - 宏观推荐 - 图片类型 UI布局
function handleMarcoRecomendPictureHtml(imageInfo, backgroundStype, validCardNum) {

    if (validCardNum == 0) {

        var fundRecommandClass2 = 'hg_frist_bg_img clearfix';

        var hg_box_html1 = '<a href="' + (imageInfo.more_direct_url ? imageInfo.more_direct_url : '') + '">\
                                <div class="'+ fundRecommandClass2 + '"\
                                style="' + backgroundStype + '">\
                                </div>\
                            </a>';
        jQuery('.hg_recommendation_fl').html(hg_box_html1);
    } else if (validCardNum == 1) {

        var hg_box_html2 = '<a href="' + (imageInfo.more_direct_url ? imageInfo.more_direct_url : "") + '">\
                                <div class="hg_second_bg_img" style="' + backgroundStype + '">\
                                </div>\
                            </a>';
        jQuery('.hg_fund_top').html(hg_box_html2);
    } else {
        var hg_box_html3 = '<div class="hg_line"></div>\
                            <a href="">\
                                <div class="hg_thrid_bg_img" style="' + backgroundStype + '">\
                                </div>\
                            </a>';
        jQuery('.hg_fund_btm').html(hg_box_html3);
    }

}
// 过滤（涨幅）两个字
function handleFormatFromFundIncType(fund_inc_type){
  var filter_text = '涨幅';
  if (fund_inc_type !== ('日'+filter_text) && fund_inc_type !== filter_text) {
    var num = fund_inc_type.length - 2;
    var str = fund_inc_type.substring(num);
    if (str === filter_text) {
      return fund_inc_type.substring(0, num);
    }
  }
  return fund_inc_type;
}

//格式化百分号（缩小字体）
function handleFormatFromPercent(percent, font_size){
  if (percent !== false && percent !== null && percent !== undefined) {
    font_size = font_size ? font_size : '50%';
    var filter_text = '%';
    var num = percent.length - 1;
    var str = percent.substring(num);
    if (percent.substring(num) === filter_text && percent !== filter_text) {
      var new_str = percent.substring(0, num);
      return new_str+'<font style="font-size:'+font_size+';">'+filter_text+'</font>';
    }
  }
  return percent;
}

//首页 - 宏观推荐 - 基金类型 UI布局
function handleMarcoRecomendFondHtml(fundInfo, backgroundStype, validCardNum) {

    fundInfo.fund_inc_type_1 = handleFormatFromFundIncType(fundInfo.fund_inc_type_1);
    fundInfo.fund_inc_rate_1 = handleFormatFromPercent(fundInfo.fund_inc_rate_1);
    if ((fundInfo.fund_inc_rate_1 == '--' || fundInfo.fund_inc_rate_1 == "") && fundInfo.fund_inc_type_1 !== "") {
        var fundIncRate1 = '<p style="color:#666;">--</p>';
        var fundInfoType1 = '<p style="color:#666;">'+ fundInfo.fund_inc_type_1 + '</p>'
    } else {
        var fundIncRate1 = '<p style="color:' + (fundInfo.fund_inc_rate_change_1 == 0 ? '#cc2e33' : '#0d9509') + ';">' + fundInfo.fund_inc_rate_1 + '</p>';
        var fundInfoType1 = '<p style="color:' + (fundInfo.fund_inc_rate_change_1 == 0 ? '#cc2e33' : '#0d9509') + ';">'+ fundInfo.fund_inc_type_1 + '</p>'
    }
    if (validCardNum == 0 && fundInfo.fund_rec_reson !== false) {

        var fundRecommandDesc = '<div class="hg_text_fl">\
                                '+ fundInfo.fund_rec_reson + '\
                             </div>';
        var fundRecommandClass2 = 'bg_img clearfix';

        var hg_box_html1 = '<div class="hongguan_to" href="/fundinfo/'+ fundInfo.fundCode + '"><div class="' + fundRecommandClass2 + '"\
                style="' + backgroundStype + '">\
                '+ fundRecommandDesc + '\
                <div class="hg_text_fr">\
                    <div class="hg_fr_title">\
                    <a href="/fundinfo/'+fundInfo.fundCode+'"><p><span class="zitiIcon">荐</span>'+ fundInfo.fundName + '</p></a>\
                    </div>\
                    <div class="hg_fr_content">\
                        '+fundIncRate1+'\
                    </div>\
                    <div class="hg_fr_type">\
                        '+ fundInfoType1 + '\
                    </div>\
                    <div class="hg_fr_btm">\
                        <p>'+ fundInfo.fund_desc + '</p>\
                    </div>\
                    <div class="hg_fr_btn"><a href="/fundinfo/'+ fundInfo.fundCode + '"><button>购买</button></a></div>\
        </div></div>';

        // console.log(fundInfo);
        
        
        jQuery('.hg_recommendation_fl').append(hg_box_html1);
    } else if (validCardNum == 0 && fundInfo.fund_rec_reson == false) {

        var fundRecommandDesc = '<div class="hg_text_fl">\
                '+ fundInfo.fund_rec_reson + '\
                </div>';
        var fundRecommandClass2 = 'bg_img clearfix';

        var hg_box_html1 = '<div class="hongguan_to" href="/fundinfo/'+ fundInfo.fundCode + '"><div class="' + fundRecommandClass2 + '"\
                style="' + backgroundStype + '">\
                '+ "" + '\
                <div class="hg_text_fr">\
                    <div class="hg_fr_title">\
                        <a href="/fundinfo/'+fundInfo.fundCode+'"><p><span class="zitiIcon">荐</span>'+ fundInfo.fundName + '</p></a>\
                    </div>\
                    <div class="hg_fr_content">\
                        '+ fundIncRate1 + '\
                    </div>\
                    <div class="hg_fr_type">\
                        '+ fundInfoType1 + '\
                    </div>\
                    <div class="hg_fr_btm">\
                        <p>'+ fundInfo.fund_desc + '</p>\
                    </div>\
                    <div class="hg_fr_btn"><a href="/fundinfo/'+ fundInfo.fundCode + '"><button>购买</button></a></div>\
        </div></div>';
        jQuery('.hg_recommendation_fl').append(hg_box_html1);
    }
    else if (validCardNum == 1) {

        var hg_box_html2 = '<div class="hongguan_to" href="/fundinfo/'+ fundInfo.fundCode + '"><div class="fund_top_bx"><div class="fund_top_title">\
        <a href="/fundinfo/'+fundInfo.fundCode+'"><p><span class="zitiIcon">荐</span>'+ fundInfo.fundName + '</p></a>\
            </div>\
            <div class="fund_top_cont">\
                '+ fundIncRate1 + '\
            </div>\
            <div class="fund_top_type">\
                '+ fundInfoType1 + '\
                </div>\
                <div class="fund_top_btm">\
                <p>'+ fundInfo.fund_desc + '</p>\
            </div>\
            <div class="fund_top_btn"><a href="/fundinfo/'+ fundInfo.fundCode + '"><button>购买</button></a></div></div></div>';
        jQuery('.hg_fund_top').append(hg_box_html2);
    } else {
        var hg_box_html3 = '<div class="hongguan_to" href="/fundinfo/'+ fundInfo.fundCode + '"><div class="fund_btm_bx"><div class="hg_line"></div>\
        <div class="fund_btm_title">\
        <a href="/fundinfo/'+fundInfo.fundCode+'"><p><span class="zitiIcon">荐</span>'+ fundInfo.fundName + '</p></a>\
            </div>\
            <div class="fund_btm_cont">\
                '+ fundIncRate1 + '\
            </div>\
            <div class="fund_btm_type">\
                '+ fundInfoType1 + '\
            </div>\
            <div class="fund_btm_btm">\
                <p>'+ fundInfo.fund_desc + '</p>\
            </div>\
            <div class="fund_btm_btn"><a href="/fundinfo/'+ fundInfo.fundCode + '"><button>购买</button></a></div></div></div>';
        jQuery('.hg_fund_btm').append(hg_box_html3);
    }

    // var hg_box_html = '' + hg_box_html1 + '\
    // <div class="hg_recommendation_fr">\
    //         <div class="' + fundRecommandClass4 + '">\
    //     ' + hg_box_html2 + '\
    //     </div>\
    //         <div class="' + fundRecommandClass6 + '">\
    //         ' + hg_box_html3 + '\
    //         </div>\
    //        </div>';

    // var hg_box_html = '<div class="hg_recommendation_fl">'+hg_box_html1+'</div><div class="hg_recommendation_fr"><div class="' + fundRecommandClass4 + '">'+hg_box_html2+'</div><div class="hg_line"></div><div class="' + fundRecommandClass6 + '">'+hg_box_html3+'</div></div><div class="menceng"></div>';

}

function thfund_handleMarcoRecomendFondHtml(fundInfo, backgroundStype, validCardNum){
    fundInfo.fund_inc_type_1 = handleFormatFromFundIncType(fundInfo.fund_inc_type_1);
    fundInfo.fund_inc_rate_1 = handleFormatFromPercent(fundInfo.fund_inc_rate_1, '24px');
    if ((fundInfo.fund_inc_rate_1 == '--' || fundInfo.fund_inc_rate_1 == "") && fundInfo.fund_inc_type_1 !== "") {
        var fontColor = '#666';
        var style = 'display:inline-block;color:'+fontColor+';';
        var fundIncRate1 = '<p class="font-familyCu" style="'+style+'">--</p>';
        var fundInfoType1 = '<p style="'+style+'">('+ fundInfo.fund_inc_type_1 + ')</p>'
    } else {
        var fontColor = fundInfo.fund_inc_rate_change_1 == 0 ? '#E60012' : '#0d9509';
        var style = 'display:inline-block;color:' + fontColor + ';';
        var fundIncRate1 = '<p class="font-familyCu" style="'+style+'">' + fundInfo.fund_inc_rate_1 + '</p>';
        var fundInfoType1 = '<p style="'+style+'">('+ fundInfo.fund_inc_type_1 + ')</p>'
    }
    var fundRecommandDesc = (validCardNum == 0 && fundInfo.fund_rec_reson) ? ('<div class="hg_text_fl">\
                                '+ fundInfo.fund_rec_reson + '\
                             </div>') : '';
    var fundRecommandClass2 = 'bg_img clearfix';

    var box_html = '<div class="hongguan_to" href="/fundinfo/'+ fundInfo.fundCode + '">\
                        <div class="' + fundRecommandClass2 + '" style="' + backgroundStype + '">\
                            <div class="hg_text_fr">\
                                <div class="hg_fr_wrapper">\
                                    <div class="hg_fr_content">\
                                        '+fundIncRate1+'\
                                    </div>\
                                    <div class="hg_fr_type">\
                                        '+ fundInfoType1 + '\
                                    </div>\
                                </div>\
                                <div class="hg_fr_title thfund-font-family-bold" style="color:'+fontColor+';">\
                                    <a href="/fundinfo/'+fundInfo.fundCode+'"><p>'+ fundInfo.fundName + '</p></a>\
                                </div>\
                                <div class="hg_fr_btm thfund-font-family-bold">\
                                    <p>'+ fundInfo.fund_desc + '</p>\
                                </div>\
                                <div class="hg_fr_btn">\
                                    <a href="/fundinfo/'+ fundInfo.fundCode + '"><button>查看详情</button></a>\
                                </div>\
                            </div>\
                            '+ fundRecommandDesc + '\
                        </div>\
                    </div>';

    // console.log(fundInfo);
    
    switch (validCardNum){
        case 0:
            var append_emement = '.hg_recommendation_fl';
            break;
        case 1:
            var append_emement = '.hg_fund_top';
            break;
        case 2:
            var append_emement = '.hg_fund_btm';
            break;
        default:
            return;
            break;
    }
    jQuery(append_emement).append(box_html);
}






// var hg_box_html = '<div class="' + fundRecommandClass1 + '">\
//                         <div class="'+ fundRecommandClass2 + '" style="' + backgroundStype + '">\
//                             '+ fundRecommandDesc + '\
//                             <div class="hg_text_fr">\
//                                 <div class="hg_fr_title"><p>'+ fundInfo.fundName + '</p></div>\
//                                 <div class="hg_fr_content"><p>'+ fundInfo.fund_inc_rate_1 + '<span></span></p></div>\
//                                 <div class="hg_fr_type"><p>'+ fundInfo.fund_inc_type_1 + '</p></div>\
//                                 <div class="hg_fr_btm"><p>'+ fundInfo.fund_desc + '</p></div>\
//                                 <div class="hg_fr_btn">\
//                                     <a class=" btn font16 pull-right btn-th-buy" href="https://etrade.thfund.com.cn/webtrade/page/fund/fundList.html?fundcode='+ fundInfo.fundCode + '">购买</a>\
//                                 </div>\
//                             </div>\
//                         </div>\
//                     </div>\
//                     ';













function format_data(obj1) {
    var content = '';
    var turl = 'https://etrade.thfund.com.cn';
    var url = 'https://etrade.thfund.com.cn';
    for (var i = 0; i < obj1.length; i++) {

        // var dayClass = 'font-green';
        // var thisYearClass = 'font-green';
        // var setupClass = 'font-green';
        // var ratioClass = 'font-green';
        // var profitClass = 'font-green';
        // var type = obj1[i]["基金类型"];
        // var isCurrency = obj1[i]["fundIsCurrency"];
        // var day = Math.round(obj1[i]["日涨幅"] * 10000) / 100;

        // if (day >= 0) { dayClass = 'font-red'; }
        // if (day == 0 && isCurrency) { day = '--'; dayClass = ''; } else { day += '%' }

        // if (isCurrency) {
        //   day = '--';
        //   dayClass = '';
        // }

        // if (obj1[i]["近1年涨幅"] === '--') {
        //   var YearInc = '--';
        //   var YearIncClass = '';
        // }else{
        //   var YearInc = Math.round(obj1[i]["近1年涨幅"] * 10000) / 100;
        //   if (YearInc >= 0) { YearIncClass = 'font-red'; }
        //   if (YearInc == 0 && isCurrency) { YearInc = '--'; YearIncClass = ''; } else { YearInc += '%' }
        // }

        // var setup = Math.round(obj1[i]["成立以来"] * 10000) / 100;
        // if (setup >= 0) { setupClass = 'font-red'; }
        // if (setup == 0 && isCurrency) { setup = '--'; setupClass = ''; } else { setup += '%' }

        // var ratio = obj1[i]["七日年化收益"];
        // if (ratio >= 0) { ratioClass = 'font-red'; }
        // if (ratio == 0 || ratio == null) { ratio = '--'; ratioClass = ''; } else { ratio += '%' }

        // var profit = obj1[i]["万份收益"];
        // if (profit >= 0) { profitClass = 'font-red'; }
        // if (profit == 0 || profit == null) { profit = '--'; profitClass = ''; }
        var isCurrency = obj1[i]["fundIsCurrency"];
        var netValue = obj1[i]['最新净值'];
        var netValueClass = obj1[i]['netValueClass'];
        var totalNetValue = obj1[i]['累计净值'];
        var totalNetValueClass = obj1[i]['totalNetValueClass'];
        var oneDay = obj1[i]['日涨幅'];
        var oneDayClass = obj1[i]['oneDayClass'];
        var oneYear = obj1[i]['近1年涨幅'];
        var oneYearClass = obj1[i]['oneYearClass'];
        var setUp = obj1[i]['成立以来'];
        var setUpClass = obj1[i]['setupIncClass'];
        var ratio = obj1[i]['七日年化收益'];
        var ratioClass = obj1[i]['incomeRatioClass'];
        var profit = obj1[i]['万份收益'];
        var profitClass = obj1[i]['incomeUnitClass'];


        var dingtou_status = obj1[i]["定投状态"];
        var buy_status = obj1[i]["购买状态"];
        if (buy_status == 0 || !buy_status) {
            var buy = '<a class="btn border-set-red btn-list-buy disabled" href>购买</a>';
        } else {
            var buy = '<a class="btn border-set-red btn-list-buy buy_enabled" href="' + turl + '/webtrade/page/fund/fundList.html?fundcode=' + obj1[i]["基金代码"] + '">购买</a>';
        }
        if (dingtou_status == 0 || !dingtou_status) {
            var dingtou = '<a class="btn btn-list-fixinvest disabled" href>定投</a>';
        } else {
            var dingtou = '<a class="btn btn-list-fixinvest fixinvest_enabled" href="' + turl + '/webtrade/page/saveplanNormal/index.html?fundcode=' + obj1[i]["基金代码"] + '">定投</a>';
        }

        if (obj1[i]['tdd_id'] === null) {
            var date = '--';
            // var dingtou = '<a class="btn btn-list-fixinvest disabled" href>定投</a>';
            // var buy = '<a class="btn border-set-red btn-list-buy disabled" href>购买</a>';
            netValue = totalNetValue = oneDay = oneYear = setUp = ratio = profit = '--';
            netValueClass = totalNetValueClass = oneDayClass = oneYearClass = setUpClass = ratioClass = profitClass = '';
            // day = YearInc = setup = ratio = profit = '--';
            // dayClass = YearIncClass = setupClass = profitClass = ratioClass = '';
        } else {
            var date = obj1[i]["date"].substring(0,4)+'-'+obj1[i]["date"].substring(4,6)+'-'+obj1[i]["date"].substring(6,8);

            // if (obj1[i]["date"] !== null) {
            //     var date = obj1[i]["date"].substring(0, 4) + '-' + obj1[i]["date"].substring(4, 6) + '-' + obj1[i]["date"].substring(6, 8);
            // } else {
            //     var date = '--';
            // }
            // obj1[i]["累计净值"] = obj1[i]["fundIsHk"] ? "--" : obj1[i]["累计净值"];
        }

        // obj1[i]['累计净值'] = Number(obj1[i]['累计净值']) == 0 ? '--' : obj1[i]['累计净值'];
        // obj1[i]['最新净值'] = Number(obj1[i]['最新净值']) == 0 ? '--' : obj1[i]['最新净值'];
        var show_fundname_length = 11;
        var newFundTagHtml = '';
        if (obj1[i]['fundIsNew']) {
          //新发基金
          var newFundTagHtml = '<span class="newFundTag">新发</span>';
          var buy = '<a class="newFundBtn" href="https://etrade.thfund.com.cn/webtrade/page/fund/fundList.html?fundcode='+obj1[i]["基金代码"]+'">认购</a>';
          var dingtou = '';
          var show_fundname_length = 8;
        }else if (obj1[i]['basicFundStatus'] === '0' || obj1[i]['block_status'] === '1'){
          var dingtou = '<a class="btn btn-list-fixinvest disabled" href>定投</a>';
          var buy =  '<a class="btn border-set-red btn-list-buy disabled" href>购买</a>';
        }else{
          // var newFundTagHtml = '';
          // var show_fundname_length = 16;
        }
        if (obj1[i]["基金名称"].length > show_fundname_length) {
            obj1[i]["基金名称"] = obj1[i]["基金名称"].substring(0, show_fundname_length) + '...';
        }
        var fundTagsHtml = '';
        var tagList = obj1[i]['基金标签'];
        if (tagList) {
            fundTagsHtml += '<div class="fund-tag">';
            for (var tagIndex = 0; tagIndex < tagList.length; tagIndex++) {
                fundTagsHtml += '<span>' + tagList[tagIndex] + '</span>';
            }
            fundTagsHtml += '</div>';
        }
        var incomeUnitTips = obj1[i]['incomeUnitTips'];
        if (isCurrency && incomeUnitTips) {
          profit += '<span class="incomeUnit-Tips-pop">'+incomeUnitTips+'<span class="incomeUnit-Tips-triangle"></span></span>';
          profitClass += ' incomeUnit-Tips';
        }
        content += '\
        <tr> \
            <td style="text-align:left;padding-left:30px;width:205px;">\
                <a href="/fundinfo/'+ obj1[i]["基金代码"] + '" style="font-family:\'方正兰亭黑简体(精简1)\',\'方正兰亭黑简体(精简2)\',\'方正兰亭黑简体\',\'Inter(细)\'!important;">' + obj1[i]["基金名称"] + '</a>\
                '+newFundTagHtml+fundTagsHtml+'\
            </td> \
            <td>\
                <a href="/fundinfo/'+ obj1[i]["基金代码"] + '">' + obj1[i]["基金代码"] + '</a>\
            </td>\
            <td>'+ netValue + '</td> \
            <td>'+totalNetValue + '</td>\
            <td class="'+ oneDayClass + '">' + oneDay + '</td> \
            <td class="'+ oneYearClass + '">' + oneYear + '</td> \
            <td class="'+ setUpClass + '">' + setUp + '</td> \
             <td class="'+ ratioClass + '" style="width:105px;">' + ratio + '</td> \
             <td class="'+ profitClass + '">' + profit + '</td>\
            <td>'+ date + '</td> \
            <td style="padding-right:10px;text-align:right;width:105px;">'+ buy + dingtou + '</td> \
        </tr>';

    }
    return content;
}

//首页 - 旗下基金 - 基金列表 UI布局
function handleFundListTypeSeachHtml() {
    var fundlistHtml = '<div class="row margin-clear">\
                            <div class="col-md-12 padding-clear">\
                            <table class="thfund-table sort-table-box" id="table2" data-toggle="table2"\
                                    data-toolbar="#toolbar" data-search="true" data-show-refresh="true"\
                                    data-show-toggle="true" data-show-columns="true" data-show-export="true"\
                                    data-detail-view="true" data-detail-formatter="detailFormatter"\
                                    data-minimum-count-columns="2" data-show-pagination-switch="true"\
                                    data-pagination="true" data-id-field="id" data-page-list="[10, 25, 50, 100, ALL]"\
                                    data-show-footer="false" data-side-pagination="server"\
                                    data-response-handler="responseHandler">\
                                    <thead>\
                                        <tr>\
                                            <th style="text-align:left;padding-left:30px;width:205px;">\
                                              <span>基金名称</span>\
                                            </th>\
                                            <th>\
                                              <span>基金代码</span>\
                                            </th>\
                                            <th id="latest_netvalue">\
                                              <span class="sortable both" class="sortable_col" sortname="netValue">单位净值</span>\
                                            </th>\
                                            <th id="total_netvalue" class="sortable_col">\
                                              <span class="sortable both" sortname="totalNetValue">累计净值</span>\
                                            </th>\
                                            <th id="trend_in_one_day" class="sortable_col">\
                                              <span class="sortable both" sortname="dayInc">日涨幅</span>\
                                            </th>\
                                            <th id="trend_in_one_year" class="sortable_col">\
                                              <span class="sortable both" sortname="yearInc">近一年涨幅</span>\
                                            </th>\
                                            <th id="trend_from_setup" class="sortable_col">\
                                              <span class="sortable both" sortname="setupInc">成立以来</span>\
                                            </th>\
                                            <th id="ratio" class="sortable_col" style="width:105px;">\
                                              <span class="sortable both" sortname="incomeRatio">七日年化收益率</span>\
                                            </th>\
                                            <th id="profit" class="sortable_col">\
                                              <span class="sortable both" sortname="incomeUnit">万份收益</span>\
                                            </th>\
                                            <th>\
                                              <span>净值日期</span>\
                                            </th>\
                                            <th style="padding-right:10px;text-align:right;width:105px;">\
                                              <span></span>\
                                            </th>\
                                        </tr>\
                                    </thead>\
                                    <tbody>\
                                        '+ format_data(selectionFundList) + '\
                                    </tbody>\
                                </table>\
                            </div>\
                    </div>';
    jQuery('#htab2').html(fundlistHtml);
    if (selectionFundList.length > 5) {
        jQuery('.thfund-fund-table-wrapper table thead').css('width', 'calc(100% - 1em)');
    } else {
        jQuery('.thfund-fund-table-wrapper table thead').css('width', '1198px');
    }

}