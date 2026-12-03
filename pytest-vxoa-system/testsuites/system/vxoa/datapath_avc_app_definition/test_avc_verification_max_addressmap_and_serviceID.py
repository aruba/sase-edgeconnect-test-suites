import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_app_definition,
    pytest.mark.test_avc_verification_max_addressmap_and_serviceID
]
class test_avc_verification_max_addressmap_and_serviceID(SystemVxoaAvcAppDefinitionTemp,TestCase):
    """
    VXOA-76833: Following sceanrios are verifed:
    1.	Address map check:
        To check the number of entries in address map at appliance, we have to refer
        “/var/opt/tms/serviceIndex/map_ip_subnet_to_service_index2” file. We can check with number of
        lines against 1M count.

    2.	ServiceID MAX value 700K:
        To check the MAX service ID number used can get from “/var/opt/tms/serviceIndex/map_service_index_to_saas_index2”.
        Last line contain the Max service ID used. This value should not cross 700k.
    Category/group: datapath_avc_app_definition
    Feature: AVC app definitions
    Supported version: 9.5.x
    author: Natasha
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def test_avc_verification_max_addressmap_and_serviceID(self):
        applianceCliToShell(self.spsessions[0])
        cmd_cd1 = "wc -l /var/opt/tms/serviceIndex/map_ip_subnet_to_service_index2 | cut -d ' ' -f 1"
        response1 = self.spsessions[0].execute(cmd_cd1)
        self.step.genInfo(
        "check the number of entries in address map at appliance /var/opt/tms/serviceIndex/map_ip_subnet_to_service_index2")
        self.step.genInfo("number of entries in address map at appliance shpuld not be more than 1M")
        assert_true(int(response1) < 1000000,"number of entries in address map at appliance is more than 1M")
        cmd_cd2 = "cat /var/opt/tms/serviceIndex/map_service_index_to_saas_index2  | cut -d'|' -f1 | sort -n | tail -n 1"
        response2 = self.spsessions[0].execute(cmd_cd2)
        self.step.genInfo(
            "check the MAX service ID number used can get from “/var/opt/tms/serviceIndex/map_service_index_to_saas_index2")
        self.step.genInfo("last service ID used value shoould not crossed 700k")
        assert_true(int(response2) < 700000, "Max. service ID used value has crossed 700k")

        applianceShellToCli(self.spsessions[0])

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)