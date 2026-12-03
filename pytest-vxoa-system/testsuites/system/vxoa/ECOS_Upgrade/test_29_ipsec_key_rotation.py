import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test29_ipsec_key_rotation
]
class Test29ipseckeyrotation(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Features: verify IPSEC key rotation.
     Description; make the settings to rotate the key in next 3 mins and verify the key rotation in audit logs,
                    also verify tunnels state.
    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test29_ipsec_key_rotation(self):
        """
        IPSEC key rotation. modify the setting to rotate the key in next 3 minutes and verify it in audit logs.
        """
        self.sps_name = ['ecva1']
        # self.tgs_name = ['TGE1']
        self.init()
        self.step.genInfo("verify IPSEC key rotation")
        rotate_key = self.config_to_rotate_ipsec_key()
        postGmsRestSession(GmsRestURL.IKELESSCONFIG, rotate_key)
        time.sleep(240)
        self.step.genStep("verify key rotated usng logs")
        self.verify_key_rotation_in_audit_log()
        self.revert_key_rotation_changes()
        self.step.genInfo("verify IPSEC udp Tunnel is up")
        state = self.allspsessions[0].execute("show interfaces tunnel to_eupval-ecvb1_MPLS1-MPLS1 summary")
        assert_true("Up - Active" in state or 'Up - Idle' in state, 'IPSEC tunnel is not up')

    def tearDown(self):
        try:
         self.step.genInfo("Restore settings as part of Tear down process.")
        except:
            pass
        finally:
            self.revert_key_rotation_changes()