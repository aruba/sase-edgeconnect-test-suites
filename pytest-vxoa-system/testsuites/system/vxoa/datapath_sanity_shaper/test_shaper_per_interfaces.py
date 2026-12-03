import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.datapath_sanity_shaper,
    pytest.mark.TestShaperPerInterface
]
class TestShaperPerInterface(SystemVxoaShaperSanityTemp, TestCase):
    """
    vxoa-3540:Shaper - per interface shaper
    author: jhuang
    """
    def init(self):
        self.spa_wan  = ApMgmGlobals.getTestbed().testbed['parameters']['SP1_APPIP']
        self.spb_wan  = ApMgmGlobals.getTestbed().testbed['parameters']['SP2_APPIP']
        self.spa_wan1 = ApMgmGlobals.getTestbed().testbed['parameters']['SP3_APPIP']
        self.spb_wan1 = ApMgmGlobals.getTestbed().testbed['parameters']['SP4_APPIP']
        self.tunnels = [
            [self.spa_wan, self.spb_wan],
            [self.spa_wan1, self.spb_wan1]
        ]
        #self.apps = ['yahoo_im', 'bluearc']
        self.apps = ['Zoom', 'bluearc']

        # Yahoo_im was not classified/recognised as real time.So changing the name to commples-link

        #self.apps = ['commplex-link', 'bluearc']
        #self.ports = [5001, 32963]
        self.ports = [8801, 32963]

        self.shapers = {
            "wan": {
                "inbound": [
                    # [tc, priority, min-bandwidth, max-bandwidth]
                    [1, 4, 0, 10],
                    [2, 1, 0, 50],
                    [3, 2, 0, 30],
                    [4, 3, 0, 10]
                ],
                "outbound": [
                    [1, 4, 0, 10],
                    [2, 1, 0, 50],
                    [3, 2, 0, 30],
                    [4, 3, 0, 10]
                ]
            },
            "wan0": {
                "inbound": [
                    [1, 4, 0, 10],
                    [2, 1, 0, 50],
                    [3, 2, 0, 30],
                    [4, 3, 0, 10]
                ],
                "outbound": [
                    [1, 4, 0, 10],
                    [2, 1, 0, 50],
                    [3, 2, 0, 30],
                    [4, 3, 0, 10]
                ]
            },
            "wan1": {
                "inbound": [
                    [1, 4, 0, 10],
                    [2, 1, 0, 20],
                    [3, 2, 0, 30],
                    [4, 3, 0, 40]
                ],
                "outbound": [
                    [1, 4, 0, 10],
                    [2, 1, 0, 20],
                    [3, 2, 0, 30],
                    [4, 3, 0, 40]
                ]
            }
        }
        self.routeMaps = [
            # [priority, Match Criteria, Destination, Fallback]
            [1000, self.apps[0], 'tunnel tunnel_1', 'pass-through'],
            [2000, self.apps[1], 'tunnel tunnel_2', 'pass-through']
        ]
        self.qosMaps = [
            # [priority, Match Criteria, Traffic Class]
            [1000, self.apps[0], 2],
            [2000, self.apps[1], 3]
        ]
        self.traffic_assigned = [2, 3]
        self.exp_bw = [
            self.sys_bw * 50 / 100,
            self.sys_bw * 30 / 100
        ]
        self.fTime = 300

    def test_ShaperPerInterface(self):
        self.systemVxoaShaperSanityTemp()

        # Change the weights for class-2 realtime and calss-3 interactive
        self.shapers = {
            "wan": {
                "inbound": [
                    # [tc, priority, min-bandwidth, max-bandwidth]
                    [1, 4, 0, 10],
                    [2, 1, 0, 70],
                    [3, 2, 0, 10],
                    [4, 3, 0, 10]
                ],
                "outbound": [
                    [1, 4, 0, 10],
                    [2, 1, 0, 70],
                    [3, 2, 0, 10],
                    [4, 3, 0, 10]
                ]
            },
            "wan0": {
                "inbound": [
                    [1, 4, 0, 10],
                    [2, 1, 0, 70],
                    [3, 2, 0, 10],
                    [4, 3, 0, 10]
                ],
                "outbound": [
                    [1, 4, 0, 10],
                    [2, 1, 0, 70],
                    [3, 2, 0, 10],
                    [4, 3, 0, 10]
                ]
            },
            "wan1": {
                "inbound": [
                    [1, 4, 0, 10],
                    [2, 1, 0, 20],
                    [3, 2, 0, 50],
                    [4, 3, 0, 20]
                ],
                "outbound": [
                    [1, 4, 0, 10],
                    [2, 1, 0, 20],
                    [3, 2, 0, 50],
                    [4, 3, 0, 20]
                ]
            }
        }
        self.exp_bw = [
            self.sys_bw * 70 / 100,
            self.sys_bw * 50 / 100
        ]
        self.configShapers(self.shapers)

        # Sleep enough time to finish sending flows
        sTime = int(self.fTime) - int(self.tTime)
        self.step.genInfo("Sending flows %s seconds after the max data rates changed." % sTime)
        time.sleep(sTime)

        # Verify that traffic is shaped accordingly
        self.verifyTrafficAssigned()
        self.verifyFlowsDataRates(offset=0, reverse=1, limit=10)