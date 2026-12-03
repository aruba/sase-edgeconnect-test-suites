import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.datapath_sanity_shaper_ec,
    pytest.mark.TestShaperInterfaceSystemBoostBandwidthDiffers
]
class TestShaperInterfaceSystemBoostBandwidthDiffers(SystemVxoaShaperSanityTemp, TestCase):
    """
    vxoa-24224:Shaper - Interface BW, System BW and boost BW differs(boost bw is less than system bw)
    author: jhuang
    """

    def init(self):
        self.boost_bw = int(applianceGet(RestURL.DEPLOYMENT)['sysConfig']['license']['ecBoostBW'])
        self.ports = [2483]
        # tcp port use 2483 instead of 5001, because 5001 is classified to ecorg application.
        self.apps = ['Oracle']

    def test_ShaperInterfaceSystemBoostBandwidthDiffers(self):
        self.systemVxoaShaperSanityTemp()

        boost_bw = 500
        self.exp_bw = [boost_bw * int(self.shapers["wan"]["inbound"][1][-1]) / 100]

        self.setBoostBandwidth(boost_bw, 'enable')

        # Sleep enough time to finish sending flows
        sTime = int(self.fTime) - int(self.tTime)
        self.step.genInfo("Sending flows %s seconds after the max data rates changed." % sTime)
        time.sleep(sTime)

        # Verify that traffic is shaped accordingly
        self.verifyTrafficAssigned()
        self.verifyFlowsDataRates(offset=0, reverse=1, limit=10)