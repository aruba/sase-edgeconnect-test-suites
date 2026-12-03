import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.TestAppMgmtConfShaperDefaultView
]
class TestAppMgmtConfShaperDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of the Shaper configuration page
    author:yizhang
    """
    def init(self):
        self.page = Shaper()
        self.exp_btn_status = {self.page.el['button def_add_shaper']:True, self.page.el['button def_del_shaper']:False}
        self.page.deleteInterfaces()
        self.el_section = self.page.be.icon(attr=self.page.el['icon cmn_block'], num=2).xpath
        self.help_section = self.page.be.icon(attr=self.page.el['icon help_section']).xpath
        self.link_section = self.page.be.icon(attr=self.page.el['icon link_section']).xpath
        self.target_url = {self.page.el['link widget_qos']:self.drive_data['url'][0]}

    def verify_button_link_text_status(self):
        """
        Verify status of button, link and text
        """
        for key,val in self.page.be.dict_filter(self.page.el,['link def_','text def_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val, section=self.el_section)
            assert_true(tgt_el.is_displayed())
            if val in self.exp_btn_status and tgt_el.type == 'button':
                self.step.genInfo("Verify '{0}' is {1}.".format(val,"enabled" if self.exp_btn_status[val] else "disabled"))
                assert_true(tgt_el.is_enabled() == self.exp_btn_status[val])
            if val in self.exp_link_status:
                self.step.genInfo("Verify '{0}' is {1}.".format(val, "enabled" if self.exp_link_status[val] else "disabled"))
                if self.exp_link_status[val]:
                    assert_true('Disabled' not in tgt_el.attr_class)
                else:
                    assert_true('Disabled' in tgt_el.attr_class)
    
    def el_is_displayed(self):
        for key,val in list(self.page.be.dict_filter(self.page.el, ['inputbox search', 'select shaper_name']).items()):
            self.step.genInfo('Verify "%s" is displayed.' % val)
            assert_true(self.page.be.auto_detect(element_type=key, ui_name=val, section=self.el_section).is_displayed())
        self.step.genInfo('Verify the status of Apply and Cancel button.')
        sec_btn_ctn = self.page.be.icon(attr=self.page.el['icon btn_ctn']).xpath
        for val in list(self.page.be.dict_filter(self.page.el, ['button apply', 'button cancel']).values()):
            assert_true(self.page.be.button(ui_name=val, section=sec_btn_ctn).is_displayed())
            assert_false(self.page.be.button(ui_name=val, section=sec_btn_ctn).is_enabled())
        self.step.genStep('Verify label is updated with the currently selected interface.')
        sec_shp1 = self.page.be.icon(attr=self.page.el['icon margin_ctn'], attr_partial=False, section=self.el_section).xpath
        assert_true(self.page.be.text(ui_name=self.page.be.select(ui_name=self.page.el['select shaper_name'], section=self.el_section).value, section=sec_shp1).is_displayed())
        self.step.genStep('Verify bandwidth inputboxes are displayed.')
        ipb_mb1 = self.page.be.inputbox(ui_name=self.page.el['inputbox def_wan_max_bw'], section=self.el_section)
        assert_true(ipb_mb1.is_enabled() and ipb_mb1.is_displayed())
        
        self.step.genStep('Verify checkbox "Enable shaper" is displayed and disabled.')
        ckb_en_shp = self.page.be.checkbox(ui_name=self.page.el['checkbox enable_shaper'], section=self.el_section, axes='preceding-sibling')
        assert_true((not ckb_en_shp.is_enabled()) and ckb_en_shp.is_displayed())
        
        max_bw = applianceGet(RestURL.SCALARS)['maxWanBandwidth']
        '''
        mb_range = self.page.el['text bw_range'] % (0, max_bw)
        self.step.genStep('Verify message "%s" is displayed.' % mb_range)
        assert_true(self.page.be.text(ui_name=mb_range).is_displayed())
        '''

        mb_range = self.page.el['text bw_range'] % (1, format(max_bw, ','))
        self.step.genStep('Verify message "%s" is displayed.' % mb_range)
        assert_true(self.page.be.text(ui_name=mb_range, section=self.el_section).is_displayed())
        
        self.step.genStep('Ten rows are displayed in the table.')
        assert_equal(len(self.page.tb.data()), 10)
        not_editable_cols = [self.page.el['table hdr_id'], self.page.el['table hdr_min_act'], self.page.el['table hdr_max_act']]
        self.step.genStep('Verify data in columns %s is not editable.' % not_editable_cols)
        for i in range(10):
            for hdr in self.page.tb.header:
                assert_equal(self.page.tb.select(row=i+1, column=hdr)['editable'], hdr not in not_editable_cols)
        
        self.step.genStep('Verify title "%s" is displayed and enabled.' % self.page.el['text pass_through_shaped_traffic'])
        sec_shp_ctn = self.page.be.icon(attr=self.page.el['icon shaper_ctn']).xpath
        tl_pst = self.page.be.text(ui_name=self.page.el['text pass_through_shaped_traffic'], section=sec_shp_ctn)
        assert_true(tl_pst.is_enabled() and tl_pst.is_displayed())
        
        self.step.genStep('Verify input box "%s" is displayed and enabled.' % self.page.el['inputbox def_max_bw'])
        ipb_mb = self.page.be.inputbox(ui_name=self.page.el['text pass_through_shaped_traffic'], ignore_hidden=True, axes='following')
        assert_true(ipb_mb.is_enabled() and ipb_mb.is_displayed())
        
        self.step.genStep('Verify button "%s" is displayed and enabled.' % self.page.el['button def_inbound'])
        btn_inbd = self.page.be.button(ui_name=self.page.el['button def_inbound'])
        assert_true(btn_inbd.is_enabled() and btn_inbd.is_displayed())
        
        self.step.genStep('Verify button "%s" is displayed and enabled.' % self.page.el['button def_outbound'])
        btn_outbd = self.page.be.button(ui_name=self.page.el['button def_outbound'])
        assert_true(btn_outbd.is_enabled() and btn_outbd.is_displayed())

        self.step.genStep('Verify button "%s" is displayed and disabled.' % self.page.el['button def_del_shaper'])
        btn_del_shp = self.page.be.button(ui_name=self.page.el['button def_del_shaper'], section=self.el_section)
        assert_true(btn_del_shp.is_displayed() and (not btn_del_shp.is_enabled()))
        
        self.step.genStep('Verify button "%s" is displayed and enabled.' % self.page.el['button def_add_shaper'])
        add_shp = self.page.be.button(ui_name=self.page.el['button def_add_shaper'], section=self.el_section)
        assert_true(add_shp.is_enabled() and add_shp.is_displayed())
        
    def test_AppMgmtConfShaperDefaultView(self):
        self.vxoaDefaultViewTemp()
