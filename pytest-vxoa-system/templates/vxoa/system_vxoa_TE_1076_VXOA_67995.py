import re

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp


class SystemVxoaTE1076VXOA67995CFDTemp(SystemVxoaTemp, unittest.TestCase):
    """
    template file for CFD TE-1076 VXOA-67995 automation scripts
    author: rbaranwal
    """

    def init(self):
        pass

    def setUp(self):
        self.base_init()
        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")
        self.sp_spoke1 = self.sps[0]
        self.sp_hub = self.sps[1]
        self.sp_spoke2 = self.sps[2]
        self.sp_spoke3 = self.sps[3]
        self.wan_int = self.drive_data["dep_interfaces"][0]
        self.BIO = self.drive_data["BIO"][0]
        self.BIOs = []
        self.hex_sys_id_spoke1 = hex(self.get_system_id(self.spsession[self.sp_spoke1['name']]))
        self.hex_sys_id_spoke2 = hex(self.get_system_id(self.spsession[self.sp_spoke2['name']]))
        for i in range(1, 8):
            self.BIOs.append(self.BIO + str(i))

    def configureNetworkRoleAndSite(self, sps=None, role=0):
        self.step.genStep("Configure network role for appliances")
        if sps is None:
            sps = self.sps
        for sp in sps:
            spid = self.getApplianceID(sp['name'])
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % spid, {"id": spid, "networkRole": role})

    def verifyTunnelsUpCount(self, sp, max_tun, loops=60, interval=15, passthroughinclude=False):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        self.step.genStep("Verify expected number of tunnels are present and up/active.")
        sess = self.spsession[sp['name']]
        for i in range(loops):
            sess.execute("no cli session paging enable")
            response = sess.execute("show tunnel summary")
            count2 = len(re. findall(r'Up -.*0.0.0.0', response))
            count1 = len(re. findall(r'Up -', response))
            if passthroughinclude:
                count = count1
                logging.info("%s tunnels are created and up/active." % count)
            else:
                count = count1 - count2
                logging.info("%s tunnels are created and up/active." % count)
            if count == max_tun:
                return
            time.sleep(interval)
        assert_true(False, "Expected number of up tunnels are not setup.")

    def get_system_id(self, spsession):
        self.step.genInfo("Getting sytem id of the appliance")
        cmd = "sc sh sys | grep 'System ID'"
        applianceCliToShell(spsession)
        output = spsession.execute(cmd)
        applianceShellToCli(spsession)
        match = re.search(r'System ID:\s+(\d+)', output)
        if match:
            sys_id = match.group(1)
            return int(sys_id)
        return

    def interfaceConfig(self, sp, interface, state=True):
        self.step.genInfo("Configuring appliance %s interface %s to %s" % (sp['name'], interface, state))
        interface_data = applianceGetBySp(RestURL.NETWORK_INTERFACES, sp)
        int_data = copy.deepcopy(interface_data)
        for ind, info in enumerate(int_data['ifInfo']):
            if info['ifname'] == interface:
                int_data['ifInfo'][ind]['admin'] = state
        appliancePostBySp(RestURL.NETWORK_INTERFACES, int_data, sp)

    def check_overlay_peer_table(self, sp, sys_id, pattern):
        match_pattern = re.compile(pattern)
        spsession = self.spsession[sp['name']]
        cmd = "tunbug no2 | grep %s" % sys_id[-4:]
        applianceCliToShell(spsession)
        output = spsession.execute(cmd)
        applianceShellToCli(spsession)
        lines = output.splitlines()
        flag = False
        for line in lines:
            match = re.search(match_pattern, line)
            if match:
                flag = True
        return flag

