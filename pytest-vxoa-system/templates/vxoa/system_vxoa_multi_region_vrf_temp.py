from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.cli_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_bgp_vrf_temp import SystemVxoaBGPvrf
import re
import time

class SystemVxoaMultiRegionvrf(SystemVxoaBGPvrf):
    """
    author: vnatarajan
    """

    # Overload the 'init' method to initialize variables
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        # Testbed Params
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sps= ApMgmGlobals.getallAppliance()
        self.spsessions = self.allspsessions
        self.vr_names=self.drive_data['VR_list']
        self.vrs = createSpecificVRInfo(self.vr_names)
        #self.tg_names=self.drive_data['tg_list']
        #self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        self.BGPCli = BGPCli(self.sps, self.spsessions)
        self.init()

