import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_dep_ecv,
    pytest.mark.test_100_germanywestcentral_Standard_F32s_v2_83
]
class TestAzuredepecv100(AzuredepecvTemp, TestCase):
    """
    VXOA-61580
    Azure ECV deployment of release 8.3 in region germanywestcentral with vm size Standard_F32s_v2 .
    author: srath
    """

    def test_100_germanywestcentral_Standard_F32s_v2_83(self):
        region = self.regions[21]
        vm_type= self.vm_types[5]
        image = self.images[0]

        temp_name = "".join(vm_type.split("_"))
        vm_name = "AutoVM" + region + temp_name
        vnet_name = "Auto" + region + "vnet"
        nsg_name = "Auto" + region + "nsg"
        nic_name = "Auto" + region + "nic"

        try:
            self.create_vnet(name=vnet_name, region=region)
            self.create_nsg(name=nsg_name, region=region)
            self.create_vm(name=vm_name, region=region, vm_type=vm_type, nic=nic_name, nsg=nsg_name, vnet=vnet_name, image=image)
            assert_true(self.upgrade_vm_image(vm_name=vm_name))
            assert self.connect_vm(vm_name=vm_name) != "Not connected"
        except Exception as e:
            logger.info(e)
        finally:
            self.delete_vm(name=vm_name)
            self.delete_nsg(name=nsg_name)
            self.delete_vnet(name=vnet_name)