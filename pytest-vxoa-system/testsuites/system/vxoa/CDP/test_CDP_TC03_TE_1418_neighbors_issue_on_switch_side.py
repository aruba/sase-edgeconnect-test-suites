import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *


pytestmark = [
    pytest.mark.VRF,
    pytest.mark.CDP,
    pytest.mark.test_CDP_TC03_TE_1418_neighbors_issue_on_switch_side
]

class test_CDP_TC03_TE_1418_neighbors_issue_on_switch_side(SystemVrfCDPTemp,TestCase):
    """
    Jira ID: VXOA-80998
    CDP:  Issue with CDP Neighbors between Ecorg (<redacted-ip>_96870) and downstream Switch - No visibility on switch Side
    author: gboga.
    Test steps:
            1. Shutdown appliance interface lan1
            2. Enable CDP on VR and Appliance
            3. Enable LLDP on VR and Appliance
            4. Wait for 70 sec
            5. Un shutdown appliance interface lan1
            6. Verify CDP and LLDP neighbors on Appliance and VR
    """

    def test_CDP_TC03_TE_1418_neighbors_issue_on_switch_side(self):

        logging.info('Shutdown %s interface on appliance %s' % (self.app_iface, self.app_name))
        self.spsession.execute("int %s shutdown" % self.app_iface)
        logging.info('Enable CDP on VR %s and %s' % (self.vr_name, self.vr_iface))
        self.configure_cdp_onvr("enable")
        logging.info('Enable CDP on Appliance %s and %s' % (self.app_name, self.app_iface))
        self.configure_cdp_onapp("enable")
        logging.info('Enable LLDP on VR %s and %s' % (self.vr_name, self.vr_iface))
        self.configure_lldp_onvr("enable")
        logging.info('Enable LLDP on Appliance %s and %s' % (self.app_name, self.app_iface))
        self.configure_lldp_onapp("enable")
        logging.info('Wait for 70 sec before checking for cdp neighbors')
        time.sleep(70)

        logging.info('un shutdown %s interface on appliance %s' % (self.app_iface, self.app_name))
        self.spsession.execute("en")
        self.spsession.execute("conf t")
        self.spsession.execute("no int %s shutdown" % self.app_iface)
        time.sleep(70)

        logging.info('Verify CDP neighbors on appliance %s' % self.app_name)
        assert_true(self.verify_cdp(), "Unable to see Cisco router entry in appliance CDP neighbors")
        logging.info('Verify LLDP neighbors on appliance %s' % self.app_name)
        assert_true(self.verify_lldp(), "Unable to see Cisco router entry in appliance LLDP neighbors")
        logging.info('Verify CDP neighbors on VR %s and %s' % (self.vr_name, self.vr_iface))
        assert_true(self.verify_cdp_on_vr(), "Unable to see Cisco router entry in VR CDP neighbors")
        logging.info('Verify LLDP neighbors on VR %s and %s' % (self.vr_name, self.vr_iface))
        assert_true(self.verify_lldp_on_vr(), "Unable to see Cisco router entry in VR LLDP neighbors")

    def tearDown(self):
        try:
            logging.info('Restore all settings.')
            self.configure_cdp_onapp("disable")
            self.configure_cdp_onvr("disable")
            self.configure_lldp_onapp("disable")
            self.configure_lldp_onvr("disable")
        except Exception as e:
            logging.info("Exception: %s" % e)
        finally:
            self.spsession.execute("no int %s shutdown" % self.app_iface)
