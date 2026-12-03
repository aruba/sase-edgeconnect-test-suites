import pytest
from api.common.apmgm_dependency import *
from api.common.appliancerestsession import RestURL,applianceGet

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.TestAppMgmtConfShaperApply
]
class TestAppMgmtConfShaperApply(unittest.TestCase):
    """
    Verify functionality of 'Apply' Button
    author:bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.shaper = Shaper()
        self.shaper.deleteInterfaces()
        
    def test_AppMgmtConfShaperApply(self):
        shaper = self.shaper
        el = shaper.el
        wan = el['text interface_wan']
        self.sec_outbd = sec_outbd = shaper.be.icon(attr=el['icon cmn_block'], num=2).xpath
        
        self.step.genStep('Update default interface shaper "%s".' % el['text interface_default'])
        shaper.be.select(ui_name=el['select shaper_name'], section=sec_outbd).set(el['text interface_default'])
        
        self.step.genStep('Modify Wan Max Bandwidth.')
        set_wan_mbw = random.randint(1,applianceGet(RestURL.SCALARS)['maxWanBandwidth'])
        shaper.be.inputbox(ui_name=el['inputbox def_wan_max_bw'], section=sec_outbd).set(set_wan_mbw)
        
        self.step.genStep('Modify Pass-Through Max Bandwidth.')
        set_pt_mbw = random.randint(0,set_wan_mbw)
        shaper.be.inputbox(ui_name=el['text pass_through_shaped_traffic'], ignore_hidden=True, axes='following').set(set_pt_mbw)
        
        self.step.genStep('Modify Traffic Class.')
        self.orig_tc = shaper.tb.data([el['table hdr_id'], el['table hdr_tn']])
        for i in range(1,11):
            shaper.tb.select(row=str(i))
            shaper.tb.set(value={el['table hdr_tn']:genRandomChar('alphabet',8), el['table hdr_pri']:random.randint(1,10),
                          el['table hdr_min_mb']:random.randint(1,100), el['table hdr_ew']:random.randint(1,10000), el['table hdr_max_mb']:random.randint(1,100),
                          el['table hdr_mwt']:random.randint(1,1000000), el['table hdr_rl']:random.randint(0,4000000000)})
        set_tc = shaper.tb.data()
        
        self.step.genStep('Click Apply button.')
        shaper.be.button(ui_name=el['button apply']).click()
        shaper.waitWaitingDialogInvisiable()
        
        self.step.genStep('Add a new shaper "%s".' % wan)
        btn_add_shp = shaper.be.button(ui_name=el['button def_add_shaper'], section=sec_outbd)
        btn_add_shp.click(0.5)
        crt_shaper_sec = shaper.be.icon(attr=el['icon dialog_crt_shp_out']).xpath
        shaper.be.button(ui_name=el['button add'], section=crt_shaper_sec).click(0.5)
        
        self.step.genStep('Click Apply button.')
        shaper.be.button(ui_name=el['button apply']).click()
        shaper.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify changes to "%s" are saved and new interface "%s" inherits the new changes via Rest URL.' % (el['text interface_default'], wan))
        shaper_rest_data = getShaperByRestURL()
        pt_mbw_rest_data = shaper.getPassThroughMaxBWByRestURL()
        self.step.genStep('Verify Wan Max Bandwidth.')
        self.step.genInfo('%s - Rest data: %s, act data: %s.' % (el['text interface_default'], shaper_rest_data['wan']['max_bw'], set_wan_mbw))
        assert_equal(shaper_rest_data['wan']['max_bw'], set_wan_mbw)
        self.step.genInfo('%s - Rest data: %s, act data: %s.' % (wan, shaper_rest_data[wan]['max_bw'], set_wan_mbw))
        assert_equal(shaper_rest_data[wan]['max_bw'], set_wan_mbw)
        
        self.step.genStep('Verify change to Pass-Through Max Bandwidth.')
        self.step.genInfo('Rest data: %s, act data: %s.' % (pt_mbw_rest_data, set_pt_mbw))
        assert_equal(pt_mbw_rest_data, set_pt_mbw)
        
        self.step.genStep('Verify change to Traffic Class.')
        self.step.genInfo('%s - Rest data: %s, act data: %s.' % (el['text interface_default'], shaper_rest_data['wan']['traffic-class'], set_tc))
        assert_true(assertRecordsEqual(shaper_rest_data['wan']['traffic-class'], set_tc))
        self.step.genInfo('%s - Rest data: %s, act data: %s.' % (wan, shaper_rest_data[wan]['traffic-class'], set_tc))
        assert_true(assertRecordsEqual(shaper_rest_data[wan]['traffic-class'], set_tc))
        
    def tearDown(self):
        try:
            self.step.genStep('Restore shaper data.')
            self.shaper.deleteInterfaces()
            mbw = applianceGet(RestURL.SCALARS)['maxWanBandwidth']
            self.shaper.be.inputbox(ui_name=self.shaper.el['inputbox def_wan_max_bw'], section=self.sec_outbd).set(mbw)
            self.shaper.be.inputbox(ui_name=self.shaper.el['text pass_through_shaped_traffic'], ignore_hidden=True, axes='following').set(mbw)
            self.shaper.be.link(ui_name=self.shaper.el['link def_restore_defaults']).click(2)
            for tc in self.orig_tc:
                self.shaper.tb.select(row=tc[0])
                self.shaper.tb.set(value=tc)
            self.shaper.be.button(ui_name=self.shaper.el['button apply']).click()
            self.shaper.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

