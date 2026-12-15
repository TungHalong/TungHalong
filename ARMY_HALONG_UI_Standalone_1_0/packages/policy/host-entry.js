/* Production entry example - no fake rows. Replace the adapter with your authorized service. */
(function(){const p=window.AH_PROFILE;window.appUI=ArmyHalongUI.mount(document.getElementById('app'),{profile:p,adapter:{async getSnapshot({moduleId}){return {source:'CHƯA KẾT NỐI NGUỒN DỮ LIỆU',period:'Chưa xác định',items:[]};}},media:{photos:[{file:'photo.jpg',title:'Hạ Long'}],banners:[]}});})();
