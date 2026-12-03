import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VxLAN,
    pytest.mark.test_904_verify_Role_Config,
    pytest.mark.test_mini
]
class Test904VerifyRoleConfig(SystemVxoaBGPEVPN,TestCase):
    """
    configure evpn-bgp peer (vni, route-targets); ensure the evpn peer comes up fine & no errors in the log.
    VXOA-XXXX	Testcase to configure bgp evpn
    steps:
    1. Configure loopback orchestration and loopback intefaces with respective subnets
    2. Configure VxLAN on GMS
    3. Configure BGP and EVPN on SP
    4. Configure route to reach loopback intf of CX switch
    5. Configure VxLAN on switch
    6. Configure BGP EVPN on switch
    7. Configure static route to reach loopback intf of sp on switch

    Testcases covered:
    1. Verify adding Role and GPID
    2. Verify Modifying Role.
    3. Verify Modifying GPID.
    4. Verify Modifying Role and GPID.
    5. Verify Deletion of Role and GPID mapping.

    author: <redacted>
    """

    def test_904_verify_Role_Config(self):
        self.init()
        self.configRolesOnSP(clearRoles=True)
        self.configRolesOnSP(createRoles=True)
        self.step.genStep("Verify adding Role and GPID")
        new_role ="Server"
        new_gpId = "5001"
        self.update_roles_on_SP(role=new_role, gpId=new_gpId, add_role=True)
        self.step.genInfo(f"New role {new_role} is added with gpid {new_gpId}")

        self.step.genStep("Verify Modifying Role")
        change_role = "HR"
        role=self.roles[-1]
        gpId=self.gpId[-1]
        self.update_roles_on_SP(role=role, change_role_name=change_role)
        self.step.genInfo(f"Now role {role} is changed to {change_role} and it's gpId is {gpId}")

        self.step.genStep("Verify Modifying GPID")
        change_gpId = "6001"
        self.update_roles_on_SP(role=change_role,gpId=change_gpId)
        self.step.genInfo(f"Now role {change_role} gpId is changed from {gpId} to {change_gpId}")

        self.step.genStep("Verify Modifying Role and GPID")
        self.update_roles_on_SP(role=change_role, gpId=gpId,change_role_name=role)
        self.step.genInfo(f"Now role {change_role} is changed {role} and gpId {change_gpId} to {gpId}")

        self.step.genStep("Verify Deletion of Role and GPID mapping")
        self.update_roles_on_SP(role=new_role, remove=True)


    def tearDown(self):
        self.init()
        self.step.genStep("Unconfig")
        self.configRolesOnSP(clearRoles=True)
        self.configRolesOnSP(createRoles=True)
        self.clearAllVRInfo(self.sws)

