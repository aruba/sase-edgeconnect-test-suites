import pytest
import re
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

from setuptools.dist import assert_string_list

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test23_ipsla
]
class Test23Ipsla(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Features: IPSLA Testing.
    Description: verfiy the IPSLA after upgrade and test VRRP ipsla with up/down action.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test23_ipsla(self):
        self.sps_name = ['ecvb1', 'ecvb2']
        # self.tgs_name = ['TGE1']
        self.init()
        vrrp = self.allspsessions[0].execute("show vrrp")
        vrrp_priority = re.search(r"Current\sPriority\s+:\s([0-9]+)", vrrp)
        self.step.genInfo("vrrp_priority:%s" % vrrp_priority[1])

        self.step.genStep('verify https ipsla monitor after upgrade')
        out = self.allspsessions[0].execute("show ip-tracking ipsla-http-debug")
        # assert_true("Final State                             : UP" in out, 'state in not UP')
        # "Final State                                         : UP"
        #assert_true(re.search(r"Final\sState\s+:\sUP", out))
        assert_true("www.goole.com" in out and "wan2" in out, "interface or url is not correct")
        self.step.genStep(
            'verify vrrp ipsla monitor after upgrade and action when monitor is breached by reducing vrrp prio')
        try:
            self.allspsessions[0].execute("interface lan0 shutdown")
            time.sleep(180)
            vrrp = self.allspsessions[0].execute("show vrrp")
            #assert_true("Current Priority          : 131" in vrrp, "current prio is not 131")
            current_vrrp_priority = re.search(r"Current\sPriority\s+:\s([0-9]+)", vrrp)
            self.step.genInfo("current_vrrp_priority:%s" % current_vrrp_priority[1])
            assert_true((int(vrrp_priority[1])-1)==int(current_vrrp_priority[1]), "vrrp_priority is not correct")
            # assert_true(re.search(r"Current\sPriority\s+:\s132", vrrp))
            self.allspsessions[0].execute("no interface lan0 shutdown")
            time.sleep(180)
            vrrp = self.allspsessions[0].execute("show vrrp")
            #assert_true("Current Priority          : 132" in vrrp, "current prio is not 132")
            current_vrrp_priority = re.search(r"Current\sPriority\s+:\s([0-9]+)", vrrp)
            self.step.genInfo("current_vrrp_priority:%s" % current_vrrp_priority[1])
            assert_true(int(vrrp_priority[1])==int(current_vrrp_priority[1]), "vrrp_priority is not correct")
            # assert_true(re.search(r"Current\sPriority\s+:\s133", vrrp))
            #assert_true("Current State             : master" in vrrp, "state should be master")
            assert_true(re.search(r"Current\sState\s+:\smaster", vrrp))
        except Exception:
            raise
        finally:
            self.allspsessions[1].execute("no interface lan0 shutdown")

        self.step.genStep(
            'verify interface ipsla monitor after upgrade and action when monitor is breached by disabling tunnel')
        try:
            self.allspsessions[1].execute("interface wan0 shutdown")
            time.sleep(90)
            state = self.allspsessions[1].execute("show interfaces tunnel Passthrough_wan2 summary")
            assert_true("Up - IP SLA Disabled" in state)
            assert_true(re.search(r"Up\s-\sIP\sSLA\sDisabled", state))
            self.allspsessions[1].execute("no interface wan0 shutdown")
            time.sleep(90)
            state = self.allspsessions[1].execute("show interfaces tunnel Passthrough_wan2 summary")
            #assert_true("Up - Active" in state)
            assert_true(re.search(r"Up\s-\sActive", state))
        except Exception:
            raise
        finally:
            self.allspsessions[0].execute("no interface wan0 shutdown")
        self.step.genStep('verify all overlay ipsla monitors are up')
        out = self.allspsessions[0].execute("show ip-tracking ipsla-if-debug")
        #assert_true("Final State                             : DOWN" not in out, 'state in not UP')
        assert_false(re.search(r"Final\sState\s+:\sDOWN", out))

    def tearDown(self):
        self.allspsessions[0].execute("no interface lan0 shutdown")
        self.allspsessions[0].execute("no interface wan0 shutdown")
        self.allspsessions[1].execute("no interface lan0 shutdown")
        self.allspsessions[1].execute("no interface wan0 shutdown")
        pass