;if (typeof flatpickr !== "undefined") {
  flatpickr.localize({
    weekdays: {shorthand: [..."日一二三四五六"], longhand: [..."日一二三四五六"].map(x=>"星期"+x)},
    months: {shorthand: Array.from({length:12},(_,i)=>(i+1)+"月"), longhand: "一 二 三 四 五 六 七 八 九 十 十一 十二".split(" ").map(x=>x+"月")},
    firstDayOfWeek: 1, rangeSeparator: " 至 ", weekAbbreviation: "周",
    scrollTitle: "滚动切换", toggleTitle: "点击切换", amPM:["上午","下午"],
    yearAriaLabel:"年份", monthAriaLabel:"月份",hourAriaLabel:"小时",minuteAriaLabel:"分钟",
    ordinal: () => "", time_24hr: true
  });
}
