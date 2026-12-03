import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.TestAppMgmtConfShaperKbpsMbpsConvert
]
class TestAppMgmtConfShaperKbpsMbpsConvert(unittest.TestCase):
    """
    sel-12 & sel-853: Verify kbps - mbps conversion in the table for both inbound and outbound.
    author:yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_AppMgmtConfShaperKbpsMbpsConvert(self):
        self.shaper = shaper = Shaper()
        el = shaper.el
        self.btn_inbd = btn_inbd = shaper.be.button(ui_name=el['button def_inbound'])
        sec_btn_ctn = shaper.be.icon(attr=el['icon btn_ctn']).xpath
        self.btn_apply = shaper.be.button(ui_name=el['button apply'], section=sec_btn_ctn)
        
        mbw = applianceGet(RestURL.SCALARS)['maxWanBandwidth']
        sec_outbd = shaper.be.icon(attr=el['icon cmn_block'], num=2).xpath
        sec_inbd = shaper.be.icon(attr=el['icon cmn_block']).xpath
        shaper.be.inputbox(ui_name=el['inputbox def_wan_max_bw'], section=sec_outbd, axes='following', ignore_hidden=True).set(mbw)
        shaper.be.link(ui_name=el['link def_restore_defaults']).click(2)
        
        btn_inbd.click(0.5)
        if not shaper.be.select(ui_name=el['select shaper_name'], ignore_hidden=True).options:
            shaper.be.button(ui_name=el['button def_add_shaper']).click(0.5)
        shaper.be.inputbox(ui_name=el['inputbox def_wan_max_bw'], section=sec_inbd, axes='following', ignore_hidden=True).set(mbw)
        self.btn_apply.click(0.5)
        shaper.waitWaitingDialogInvisiable()
        btn_outbd = shaper.be.button(ui_name=el['button def_outbound'])
        test_data = [[sec_outbd, btn_outbd, 'outbound'], [sec_inbd, btn_inbd, 'inbound']]
        for td in test_data:
            self.step.genStep('Switch to "%s" direction.' % td[2])
            td[1].click(0.5)
            current_interface = shaper.be.select(ui_name=el['select shaper_name'], section=td[0]).value
            self.step.genStep('Check the values displayed in Max and Min bandwidth column of the table. The values should be in kbps.')
            act_val = shaper.tb.data()
            exp_val = getShaperByRestURL(direction=td[2])[current_interface if current_interface != shaper.el['text interface_default'] else 'wan']['traffic-class']
            self.step.genInfo('Act_val: %s, exp_val: %s.' % (act_val, exp_val))
            assert_true(assertRecordsEqual(act_val, exp_val))
            
            self.step.genStep('Click on "Mbps" link on top right corner of the table.')
            shaper.be.link(ui_name=el['link def_mbps'], section=td[0]).click(2)
            
            self.step.genStep('Verify the Min/Max Bandwidth columns are updated.')
            act_hdr = sorted(shaper.tb.header)
            exp_hdr_el = shaper.be.dict_filter(el, ['table '])
            exp_hdr = sorted(exp_hdr_el.values())
            self.step.genInfo("Act_hdr: %s, exp_hdr: %s." % (act_hdr, exp_hdr))
            assert_equal(act_hdr, exp_hdr)
            
            self.step.genStep('Verify that units should be correctly calculated for all the computed fields (1024 kb = 1 MB).')
            act_val = shaper.tb.data()
            exp_val = getShaperByRestURL(kbps=False, direction=td[2])[current_interface if current_interface != shaper.el['text interface_default'] else 'wan']['traffic-class']
            self.step.genInfo('Act_val: %s, exp_val: %s.' % (act_val, exp_val))
            assert_true(assertRecordsEqual(act_val, exp_val))
            
            self.step.genStep('Click on "Kbps" link on top right corner of the table')
            shaper.be.link(ui_name=el['link def_kpbs'], section=td[0]).click(2)
            
            self.step.genStep('Verify the Min/Max Bandwidth columns are updated.')
            act_hdr = sorted(shaper.tb.header)
            exp_hdr = sorted(shaper.be.dict_filter(el, ['table ']).values())
            self.step.genInfo("Act_hdr: %s, exp_hdr: %s." % (act_hdr, exp_hdr))
            assert_equal(act_hdr, exp_hdr)
            
            self.step.genStep('Verify that units should be correctly calculated for all the computed fields (1024 kb = 1 MB).')
            act_val = shaper.tb.data()
            exp_val = getShaperByRestURL(direction=td[2])[current_interface if current_interface != shaper.el['text interface_default'] else 'wan']['traffic-class']
            self.step.genInfo('Act_val: %s, exp_val: %s.' % (act_val, exp_val))
            assert_true(assertRecordsEqual(act_val, exp_val))
        
    def tearDown(self):
        try:
            self.step.genStep('Delete shapers for inbound.')
            self.btn_inbd.click(0.5)
            self.shaper.be.button(ui_name=self.shaper.el['button def_del_shaper']).click(0.5)
            del_shaper_sec = self.shaper.be.icon(attr=self.shaper.el['icon dialog_del_shp']).xpath
            self.shaper.be.button(ui_name=self.shaper.el['button delete'], section=del_shaper_sec).click(0.5)
            self.btn_apply.click(0.5)
            self.shaper.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

