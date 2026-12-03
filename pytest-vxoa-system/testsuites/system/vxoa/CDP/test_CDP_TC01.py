import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *


pytestmark = [
    pytest.mark.VRF,
    pytest.mark.CDP,
    pytest.mark.test_CDP_TC01
]

class Test_CDP_TC01(SystemVrfCDPTemp,TestCase):
    """
    Jira ID: VXOA-60406
    CDP: Enble CDP on appliance lan iface and on VR and verify VR entry in appliance.   #Default seg
    Make VR interface down and verify the entry
    author: D.Daneswari.
    """

    def init(self):
        self.enable_vrf()

    def test_CDP_TC01(self):
        self.configure_cdp_onvr("enable")
        self.configure_cdp_onapp("enable")
        logging.info('Wait for 60 sec before checking for cdp neighbors')
        time.sleep(60)
        assert_true(self.verify_cdp(),"Unable to see Cisco router entry in appliance")
        self.config_iface_onvr("disable")
        logging.info('Wait for 300sec (actual hold time is 180 sec) before checking for cdp neighbors')
        time.sleep(300)
        assert_false(self.verify_cdp(), "able to see Cisco router entry in appliance, which should not be present after iface down")
    def tearDown(self):
        try:
            logging.info('Restore all settings.')
            self.config_iface_onvr("enable")
            self.configure_cdp_onapp("disable")
            self.configure_cdp_onvr("disable")
        except Exception as e:
            logging.info("Exception: %s" % e)
        finally:
            self.disable_vrf()
