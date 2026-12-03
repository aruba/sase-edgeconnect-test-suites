import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.Test_NextHop200,
    pytest.mark.test_99_next_Hop_teardown
]
class test99NextHopTearDown( systemVxoaSpirent200NextHopTemp, TestCase):
    """
        Feature: 200 next Hop
        =======

        Testcase: TC99 | TearDown the setup and bring testbed to pre suite execution status
        ---------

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

        Steps :
        --------
        1. Remove Apply overlay on Orchestrator
        2. Delete overlay on Orchestrator
        3. Delete ACL on all Appliances ECV-A, ECV-A2, ECV-B
        4. Delete Route policy on all Appliances ECV-A, ECV-A2, ECV-B

        support: <redacted-ip>+
        author: Pavan
    """
    def init(self):
        self.step.genStep(" Inside Init of TC 99")
        try:
            self.step.genStep("TC 99: Delete BGP NEIGBOR ")
            self.deleteBGPNeighbor()
            self.step.genStep("TC 99: Disable BGP Config ")
            self.disableBGPCOnfig()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.config_VR(config=False)
        except Exception as e:
            self.step.genWarning("Exception in TC 99 :  %s" % e)
        finally:
            self.step.genStep('****** Test  Complete  in TC99!!! ******')

    def test_99_next_Hop_teardown(self):
        self.step.genStep("teardown:  TC:99 Delete Overlay")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.configACL(state="disable")


