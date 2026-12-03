import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_link_aggregation,
    pytest.mark.test_tc_00_link_aggregation_setup
]
class TestTC00LinkAggregationSetup(SystemLinkAggregationTemp, TestCase):
    """
    VXOA-59765: Testcase to setup environment for link aggregation Feature Test.
    author: rbaranwal
    """

    def test_tc_00_link_aggregation_setup(self):
        for sp in self.sps:
            self.spsession[sp['name']].execute("system routing inline")
            self.spsession[sp['name']].execute("wr mem")
        self.reboot_appliances(wait_time=600)
        for sp in self.sps:
            if self.keyword:
                # For physical testbed
                cmds = [
                    "system bonding interface %s portlist %s" % ("blan0", self.blan0_param['portlist']),
                    "system bonding interface %s portlist %s" % ("blan1", self.blan1_param['portlist']),
                    "system bonding interface %s portlist %s" % ("bwan0", self.bwan0_param['portlist']),
                    "system bonding interface %s portlist %s" % ("bwan1", self.bwan1_param['portlist'])
                ]
                for cmd in cmds:
                    self.spsession[sp['name']].execute(cmd)
            self.step.genInfo("Applying Labels to interfaces for appliance: %s" % sp['name'])
            self.update_deployment_profile(sp=sp, label_update=True, interfaces=self.drive_data['dep_interfaces'],
                                           labels=self.drive_data['dep_labels'])

    def tearDown(self):
        pass
