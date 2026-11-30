;(function($){
  $('.thfund-sub-menu-item a').hover(function(){
    if ($(this).next().length) {
      $(this).next().show();
      $(this).parents('.thfund-sub-menu').width($(this).parents('.thfund-sub-menu-item').width()+250);
      if ($(this).parents('.thfund-sub-menu-item-wrap').css('float') === 'left') {
        $(this).parents('.thfund-sub-menu-item').css({'margin-left':'250px'});
      }
    }else{
      $(this).parents('.thfund-sub-menu').width($(this).parents('.thfund-sub-menu-item').width());
      $(this).parents('.thfund-sub-menu-item').css({'margin-left':'0px'});
    }
    $(this).parents('.thfund-sub-menu-item').find('li').removeClass('thfund-sub-menu-item-selected')
    $(this).parent().addClass('thfund-sub-menu-item-selected')
  },function(){
    var sub_menu_item_element = $(this).parents('.thfund-sub-menu-item');
    sub_menu_item_element.find('li').removeClass('thfund-sub-menu-item-selected')
    $(this).next().hide();
    if (sub_menu_item_element.find('li.active').size() > 0) {
      sub_menu_item_element.find('li.active').addClass('thfund-sub-menu-item-selected');
      var active_length = sub_menu_item_element.find('li.active').find('img').length;
      $(this).parents('.thfund-sub-menu').width(sub_menu_item_element.width() + (active_length ? 250 : 0));
      var float_left = $(this).parents('.thfund-sub-menu-item-wrap').css('float') === 'left'
      sub_menu_item_element.css({'margin-left':((active_length && float_left) ? 250 : 0) + 'px'});
    }else{
      $(this).parents('.thfund-sub-menu').width(sub_menu_item_element.width());
      sub_menu_item_element.css({'margin-left':'0px'});
    }
  });
  $('.thfund-sub-menu').each(function(){
    var li_element = $(this).find('.thfund-sub-menu-item li');
    var li_element_count = li_element.size();
    var slice_index = Math.ceil(li_element_count/2);
    if (li_element_count > 4 && li_element.find('img').size() > 0) {
      li_element.slice(0, slice_index).wrapAll('<div class="thfund-sub-menu-item-wrap" style="float:right;margin-left:50px;"></div>')
      li_element.slice(slice_index).wrapAll('<div class="thfund-sub-menu-item-wrap" style="float:right;"></div>')
    }else{
      li_element.slice(0, li_element_count).wrapAll('<div class="thfund-sub-menu-item-wrap" style="float:right;"></div>')
    }
  });
  $('.navbar-nav > li > h5 > a').hover(function(){
    var offset_right = $(document).width() - $(this).offset().left - $(this).width();
    var dropdown_element = $(this).parents('.dropdown');
    if (offset_right < 440 && dropdown_element.find('.thfund-sub-menu .thfund-sub-menu-item img').size() > 0) {
      dropdown_element.find('.thfund-sub-menu').css({'left':'auto', 'right':'0'});
      dropdown_element.find('.thfund-sub-menu .thfund-sub-menu-item img').css({'right':'auto', 'left':'10px'});
      dropdown_element.find('.thfund-sub-menu .thfund-sub-menu-item .thfund-sub-menu-item-wrap').css({'float':'left', 'margin-left':'0'});
      dropdown_element.find('.thfund-sub-menu .thfund-sub-menu-item .thfund-sub-menu-item-wrap').eq(1).css({'margin-left':'50px'});
    }
    var active_element = dropdown_element.find('.thfund-sub-menu-item li.active');
    if(active_element.size() > 0){
      active_element.addClass('thfund-sub-menu-item-selected');
      if (offset_right < 440) {
        if (active_element.find('img').size() > 0) {
          dropdown_element.find('.thfund-sub-menu-item').css({'margin-left':'250px'});
        }
      }
      if (active_element.find('img').size() > 0) {
        dropdown_element.find('.thfund-sub-menu').width(dropdown_element.find('.thfund-sub-menu-item').width()+250);
      }
    }
  });
})(jQuery);