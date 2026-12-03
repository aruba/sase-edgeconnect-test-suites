import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_link_aggregation,
    pytest.mark.test_tc_03_link_aggregation_deployment_wan
]
class TestLinkAggregationLinkGroups(SystemLinkAggregationTemp, TestCase):
    """
    VXOA-60324: verify link aggregation with multiple blan0, bwan0, blan1, bwan1 port group configurations.
    feature: Link Aggregation
    author: rbaranwal
    """

    def init(self):
        self.orig_channelgroup = self.getChannelGroup(self.sp1)
        self.orig_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sp1)
        self.link_groups = self.drive_data['link_groups' + self.keyword]

    def test_tc_03_link_aggregation_deployment_wan(self):
        for wan_group in self.link_groups:
            group_comb = wan_group.split(',')
            self.channelgroup_name = group_comb[0]
            portlist = ','.join(group_comb[1:])
            self.step.genStep("Configuring channelgroup %s with ports %s" % (self.channelgroup_name, portlist))
            self.del_interface(self.sp1, self.channelgroup_name)
            self.deleteChannelGroup(channel_group=self.channelgroup_name)
            #for port in group_comb[1:]:
            self.delete_interfaces_with_specific_ports(self.sp1, group_comb[1:])
            self.AddChannelGroup(channel_group=self.channelgroup_name, portlist=portlist)
            self.step.genStep("channelgroup %s with ports %s configured on appliance %s" % (self.channelgroup_name, portlist, self.sp1['name']))
            self.step.genStep("Verifying channel group %s with portlist %s is added on link aggregation page" % (self.channelgroup_name, portlist))
            channelgroups = self.getChannelGroup()
            assert_true(self.channelgroup_name in channelgroups)
            assert_true(channelgroups[self.channelgroup_name]['portlist'] == portlist)
            self.step.genStep("channel group %s with portlist %s is present on link aggregation page" % (self.channelgroup_name, portlist))
            self.deleteChannelGroup(channel_group=self.channelgroup_name)
            self.restore_deployment(sp=self.sp1)

    def tearDown(self):
        self.restore_deployment(sp=self.sp1)
