import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.bgp,
    pytest.mark.test_bgp_graceful_restart
]
class TestBgpGracefulRestart(unittest.TestCase):
    """
    Verify web UI function about graceful restart works well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_bgp_graceful_restart(self):
        bgp = ConfBgp()
        asn = random.randint(1,3999)
        router_id = "%s.%s.%s.%s" % (random.randint(1,126), random.randint(1,254), random.randint(1,254),random.randint(1,254))
        self.sps = ApMgmGlobals.getAppliance()
        self.spsessions = ApplianceSession(self.sps)

        self.step.genStep("enable the bgp and set key data for it.")
        self.el_section = bgp.be.icon(attr=bgp.el['icon page_content']).xpath
        bgp.be.switch(ui_name=bgp.el['switch def_enable'],section=self.el_section).set(True)
        bgp.be.inputbox(ui_name=bgp.el['inputbox def_route'],section=self.el_section).set(router_id)
        bgp.be.inputbox(ui_name=bgp.el['inputbox def_system'],section=self.el_section).set(asn)

        self.step.genStep('Enable graceful restart set correct max restart time and stale path time.')
        bgp.be.checkbox(ui_name=bgp.el['checkbox def_restart']).set(True)
        bgp.be.inputbox(ui_name=bgp.el['inputbox def_max_restart_time']).set(240)
        bgp.be.inputbox(ui_name=bgp.el['inputbox def_stale_path_time']).set(300)

        self.step.genStep('Apply the setting.')
        bgp.be.button(ui_name=bgp.el['button def_apply']).click()
        bgp.waitWaitingDialogInvisiable()
        #assert_true(bgp.be.text(ui_name=bgp.el['text suc_apply']).is_displayed())

        self.step.genStep('Verify the config-data about graceful restart is right through checking rest URL.')
        rest_data = applianceGet(RestURL.BGP_CONFIG)
        assert_true(rest_data['graceful_restart_en'])
        assert_equal(rest_data['max_restart_time'], 240)
        assert_equal(rest_data['stale_path_time'], 300)

        self.step.genStep('Input negative data to input boxes for max restart time and stale path time and verify error'
                          ' message will be given.')
        neg_vals = [genRandomChar("alphabet", 2), genRandomChar("spec_char", 2), 0, 3601]
        ipb_mrt = bgp.be.inputbox(ui_name=bgp.el['inputbox def_max_restart_time'])
        ipb_spt = bgp.be.inputbox(ui_name=bgp.el['inputbox def_stale_path_time'])
        for ipb in [ipb_mrt, ipb_spt]:
            for neg in neg_vals:
                self.step.genInfo('Input negative value "{}".'.format(neg))
                ipb.set(neg)
                self.step.genInfo('Verify error message is given.')
                assert_true('must be a number' in bgp.be.icon(attr=bgp.el['id global_msg']).text)
                self.step.genInfo('Input correct data and verify error message is concealed.')
                ipb.set('100')
                assert_false(bgp.be.icon(attr=bgp.el['id global_msg']).is_displayed())

    def tearDown(self):
        try:
            self.spsessions.execute("bgp disable")
            self.spsessions.execute("bgp router-id 0.0.0.0")
            self.spsessions.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
        
