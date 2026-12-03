import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.Test_NextHop200,
    pytest.mark.test_00_Next_Hop_Setup
]
class test00NextHopSetup(systemVxoaSpirent200NextHopTemp, TestCase):
    """
        Feature: 200 next Hop
        =======

        Topology:
        ---------
                                              VPLS Configured
                                            -------------------
        Spirent STC v3 --------------------|VR1-------------VR2|---------------- Spirent STC v2
        BGP Routes                         --------------------                 200 Next hop devices Emulated
        generated &                          |             |
        Injected                             |             |
                                             |             |
                                        ECVA-A[DUT]        ECV-B

        Steps to setup the Automation Environment:
        --------------------------------

        1. Connect to Spirent Chassis and reserve the ports
        2. Create BGP neighbour device on Spirent v2
        3. Inject BGP routes from Spirent v2
        4. Create 200 next hop devices on Spirent V3
        5. Resolve Arp and Start all the devices
        6. Remove any applied overlays
        7. Delete any stale overlays
        8. Configure Appliance ACL on all Appliances
        9. Create Overlay and apply to all appliances
        10. Configure ROute policy to allow traffic through passthrough tunnels on all appliances
        11. Enable BGP and configure globally on the orchestrator
        12. Add BGP Neighbour on the orchestrator

        support <redacted-ip>+
        author: Pavan
    """

    def init(self):
        self.step.genStep(" Insifde Init of test 00 file ")

    def test_00_Next_Hop_Setup(self):
        self.spirentConfiguration()
        self.step.genInfo(" Wait for  30 seconds for Spirent configuration to Settle")
        time.sleep(30)
        self.config_VR()
        self.step.genStep(" Update labels on deployment page in gms")
        self.update_deployment_profile(sp=self.sps[0], all_update=False, label_update=True, interfaces=["wan0", "wan2"],
                                       labels=[self.dep_labels[0], self.dep_labels[2]], fwmode_update=True, fwmodes=[self.dep_fwmodes[0], self.dep_fwmodes[1]])
        self.update_deployment_profile(sp=self.sps[1], all_update=False, label_update=True, interfaces=["wan0"], labels=[self.dep_labels[1]])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, label_update=True, interfaces=["wan0"], labels=[self.dep_labels[0]])
        self.step.genInfo(" Creating Overlay ")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.configACL()
        overlay_id = self.createOverlay()
        self.applyOverlay(overlay_id)
        self.step.genStep("Configure route policy to allow passthrough traffic ")
        for i in range(int(len(self.sps))):
            tun_id = self.getTunnelId(self.spsessions[i])
            self.addpolicyroute(sp=self.sps[i],passthrough_tunnel=tun_id)
        self.step.genStep("Wait 60 seconds for Route policy to get updated")
        time.sleep(60)
        self.configBGP()
        self.step.genStep("Configure BGP Neighbor on the Appliance ")
        self.addBGPNeighbor()

    def tearDown(self):
        try:
            self.step.genStep("teardown: In Setup 00 ")
            if self.stc_flag:
                self.step.genStep("teardown: Disconnecting Spirent")
                self.disconnectSpirent()
        except Exception as e:
            self.step.genWarning("Exception in teardown in Setup TC:00 :  %s" % e)
        finally:
            self.step.genStep('****** Tear Down  Complete  in Setup TC:00 !!! ******')