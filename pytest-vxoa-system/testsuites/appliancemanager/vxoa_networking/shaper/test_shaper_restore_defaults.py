import pytest
from api.common.apmgm_dependency import *
from api.common.appliancerestsession import RestURL,applianceGet

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.TestAppMgmtConfShaperRestoreDefaults
]
class TestAppMgmtConfShaperRestoreDefaults(unittest.TestCase):
    """
    Verify functionality of 'Restore Defaults' link with 'Apply' button
    author:yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.shaper = Shaper()
        self.shaper.deleteInterfaces()
        
    def test_AppMgmtConfShaperRestoreDefaults(self):
        shaper = self.shaper
        el = shaper.el
        wan0 = el['text interface_wan0']
        self.sec_outbd = sec_outbd = shaper.be.icon(attr=el['icon cmn_block'], num=2).xpath
        sec_btn_ctn = shaper.be.icon(attr=el['icon btn_ctn']).xpath
        self.btn_apply = shaper.be.button(ui_name=el['button apply'], section=sec_btn_ctn)
        
        self.step.genStep('Change the values of "WAN Traffic" and "Pass-through Shaped Traffic".')
        wan_mbw = random.randint(1, applianceGet(RestURL.SCALARS)['maxWanBandwidth'])
        pt_mbw = random.randint(0, wan_mbw)
        shaper.be.inputbox(ui_name=el['inputbox def_wan_max_bw'], section=sec_outbd).set(wan_mbw)
        shaper.be.inputbox(ui_name=el['text pass_through_shaped_traffic'], ignore_hidden=True, axes='following').set(pt_mbw)
        
        self.step.genStep('Edit/Add the values in the existing rows of the table for Name, Priority, Min Bandwidth (%), Max Bandwidth (%), Excess and Max Wait Time.')
        self.orig_tc = shaper.tb.data([el['table hdr_id'], el['table hdr_tn']])
        for i in range(1,11):
            shaper.tb.select(row=str(i))
            shaper.tb.set(value={el['table hdr_tn']:genRandomChar('alphabet',8), el['table hdr_pri']:random.randint(1,10), 
                          el['table hdr_min_mb']:random.randint(1,100), el['table hdr_ew']:random.randint(1,10000), el['table hdr_max_mb']:random.randint(1,100),
                          el['table hdr_mwt']:random.randint(1,1000000)})
        
        if1_tc = shaper.tb.data([el['table hdr_id'], el['table hdr_tn']])
        
        self.step.genStep('Click on "Apply" button.')
        self.btn_apply.click()
        shaper.waitWaitingDialogInvisiable()
        
        self.step.genStep('Add another new shaper interface.')
        btn_add_shp = shaper.be.button(ui_name=el['button def_add_shaper'], section=sec_outbd)
        btn_add_shp.click(0.5)
        crt_shaper_sec = shaper.be.icon(attr=el['icon dialog_crt_shp_out']).xpath
        shaper.be.button(ui_name=el['button add'], section=crt_shaper_sec).click(0.5)
        
        if2_tc = shaper.tb.data()
        
        self.step.genStep('Click on "Apply" button.')
        self.btn_apply.click()
        shaper.waitWaitingDialogInvisiable()
        
        self.step.genStep('Switch to "%s", click on link "Restore Defaults".' % el['text interface_default'])
        shaper.be.select(ui_name=el['select shaper_name'], section=sec_outbd).set(el['text interface_default'])
        shaper.be.link(ui_name=el['link def_restore_defaults'], section=sec_outbd).click(2)
        
        if1_tc_restore = shaper.tb.data()
        
        self.step.genStep('Click on "Apply" button.')
        self.btn_apply.click()
        shaper.waitWaitingDialogInvisiable()
        
        shaper_rest_data = getShaperByRestURL()
        pt_mbw_rest_data = shaper.getPassThroughMaxBWByRestURL()
        self.step.genStep('Verify the value in column "%s" is not restored.' % el['table hdr_tn'])
        self.step.genInfo('Act_data: %s, rest_data: %s.' % (if1_tc, selColumns(shaper_rest_data['default']['traffic-class'], [0,1])))
        assert_true(assertRecordsEqual(if1_tc, selColumns(shaper_rest_data['default']['traffic-class'], [0,1])))
        
        self.step.genStep('The values in the table should be restored to the default values of the Appliance.')
        self.step.genInfo('Act_data: %s, rest_data: %s.' % (if1_tc_restore, shaper_rest_data['default']['traffic-class']))
        assert_true(assertRecordsEqual(if1_tc_restore, shaper_rest_data['default']['traffic-class']))
        self.step.genInfo('Wan rest data: %s, Wan0 rest data: %s.' % (shaper_rest_data['wan']['traffic-class'], shaper_rest_data['default']['traffic-class']))
        assert_true(assertRecordsEqual(shaper_rest_data['wan']['traffic-class'], shaper_rest_data['default']['traffic-class']))
        
        self.step.genStep('"WAN Traffic" and "Pass-through Shaped Traffic" should not change when user clicks on "Restore Defaults" link.')
        self.step.genInfo('Act_data: %s, rest_data: %s.' % (wan_mbw, shaper_rest_data['wan']['max_bw']))
        assert_equal(wan_mbw, shaper_rest_data['wan']['max_bw'])
        self.step.genInfo('Act_data: %s, rest_data: %s.' % (pt_mbw, pt_mbw_rest_data))
        assert_equal(pt_mbw, pt_mbw_rest_data)
        
        self.step.genStep('Verify the shaper data of new interface "%s" is not restored.' % wan0)
        self.step.genInfo('Act_data: %s, rest_data: %s.' % (wan_mbw, shaper_rest_data[wan0]['max_bw']))
        assert_equal(wan_mbw, shaper_rest_data[wan0]['max_bw'])
        self.step.genInfo('Act_data: %s, rest_data: %s.' % (if2_tc, shaper_rest_data[wan0]['traffic-class']))
        assert_true(assertRecordsEqual(if2_tc, shaper_rest_data[wan0]['traffic-class']))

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
            self.btn_apply.click()
            self.shaper.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
