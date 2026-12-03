import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_ipv6_segmentation_temp import SystemVxoaIPv6SegmentationTemp
from api.cli.configurationcli import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_segmentation_internal_subnets,
    pytest.mark.test_01_ipv6_segmentation_internal_subnets_verfiy_default_and_add_modify_delete
]
class Test_01_ipv6_segmentation_internal_subnets_verfiy_default_and_add_modify_delete(SystemVxoaIPv6SegmentationTemp,TestCase):
    """
    VXOA-:Verify internal v6 address list and add/remove verify,
    Description:Add/Delete an IPv6 address and verify that it gets added to default and non-default segment
    Supported Version:<redacted-ip>+
    author: Jkumar

    steps:
        1.  Verify default internal v6 subnets.
        2. Add new subnets with segments all
        3. delete Added new subnets with segments all
        4. Add new subnets with segments default
        5. Add new subnets with segments non default segment
        6. remove subnets with segments non default segment
        7. Verify cli using tunbug noi

    """

    def setUp(self):
        self.init()
        self.internal_v6_subnets  = self.drive_data['internal_v6_subnets']
        self.public_v6_subnets = self.drive_data['public_v6_subnets']
        self.step.genStep("Get the internal subnets in gms config")
        self.data = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)



    def test_01_ipv6_segmentation_internal_subnets_verfiy_default_and_add_modify_delete(self):
        self.step.genStep('verify internal v6 subnets')
        v6_subnets = self.get_internal_subnets()
        assert_true(len(v6_subnets) > 0, "Internal v6 subnets are not present")
        assert_true(set(self.internal_v6_subnets) == set(v6_subnets), "Internal v6 subnets are not matching with the expected subnets")
        self.verify_internal_subnets_on_cli(subnets=self.internal_v6_subnets)
        self.step.genStep(('subnets not contain Global unicast address ' + lab_credentials.get('ip6_0063') + '/3'))
        assert_true(not any(subnet.startswith("2000") for subnet in v6_subnets), ("Internal v6 subnets contain Global unicast address " + lab_credentials.get('ip6_0063') + "/3"))
        self.step.genStep('Add new subnets with segments all')
        self.modify_internal_subnets(subnet_to_add=self.public_v6_subnets)
        time.sleep(60)
        v6_subnets = self.get_internal_subnets()
        assert_true(all(x in v6_subnets for x in self.public_v6_subnets))
        self.verify_internal_subnets_on_cli(subnets=self.internal_v6_subnets)
        self.verify_internal_subnets_on_cli(subnets=self.public_v6_subnets)
        self.step.genStep('delete Added new subnets with segments all')
        self.modify_internal_subnets(subnet_to_remove=self.public_v6_subnets)
        time.sleep(60)
        v6_subnets = self.get_internal_subnets()
        assert_false(any(x in v6_subnets for x in self.public_v6_subnets))

        self.step.genStep('Add new subnets with segments default')
        self.modify_internal_subnets(segment="Default",subnet_to_add=self.public_v6_subnets)
        time.sleep(30)
        v6_subnets = self.get_internal_subnets(segment='Default')
        assert_true(all(str(self.get_segment_id(segment='Default')) + ':' + x in v6_subnets for x in self.public_v6_subnets))

        self.step.genStep('Add new subnets with segments %s' % self.vrf[0])
        self.modify_internal_subnets(segment=self.vrf[0], subnet_to_add=self.public_v6_subnets)
        time.sleep(30)
        v6_subnets = self.get_internal_subnets(segment=self.vrf[0])
        assert_true(all(str(self.get_segment_id(segment=self.vrf[0])) + ':' + x in v6_subnets for x in self.public_v6_subnets))

        self.step.genStep('remove subnets with segments %s' % self.vrf[0])
        self.modify_internal_subnets(segment=self.vrf[0], subnet_to_remove=self.public_v6_subnets)
        time.sleep(120)
        v6_subnets = self.get_internal_subnets(segment=self.vrf[0])
        assert_false(any(str(self.get_segment_id(segment=self.vrf[0])) + ':' + x in v6_subnets for x in self.public_v6_subnets))

        self.step.genStep('remove subnets with segments %s' % self.vrf[2])
        self.modify_internal_subnets(segment=self.vrf[2], subnet_to_remove=self.public_v6_subnets)
        time.sleep(120)
        v6_subnets = self.get_internal_subnets(segment=self.vrf[2])
        assert_false(
            any(str(self.get_segment_id(segment=self.vrf[2])) + ':' + x in v6_subnets for x in self.public_v6_subnets))
        self.verify_internal_subnets_on_cli(subnets=self.internal_v6_subnets)
        self.verify_internal_subnets_on_cli(subnets=self.public_v6_subnets,cond=False)
    def tearDown(self):
        try:
            postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, self.data)
            self.step.genInfo("Waiting for internal subnets to get applied to appliances")
            time.sleep(60)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass


    def verify_internal_subnets_on_cli(self,subnets=None,cond=True):
        if subnets:
            out = self.spsessions[0].execute("tunbug noi")
            if cond:
                assert_true(all(i in out for i in subnets),"subnets not found")
            else:
                assert_false(all(i in out for i in subnets), "subnets not found")




