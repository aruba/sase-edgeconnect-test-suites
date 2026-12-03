from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.appliancerestsession import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.vrcli import *
import pprint

import ipaddress
# import re
# from __future__ import unicode_literals


class SystemVxoaRouteLeakageTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    This is a template for route leakage testcases.
    author: lab_user
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.interfaces = {}
        self.labels = {}
        self.vrfs = {}
        self.gms_rest = GmsRest()
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in ['a']]
        self.sp_names= self.drive_data['sp_names']
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.BIO1 = self.drive_data["BIO"][0]
        for sp in self.sps:
            self.interfaces[sp['name']] = self.drive_data['%s_dep_interfaces' % sp['name']]
            self.labels[sp['name']] = self.drive_data['%s_dep_labels' % sp['name']]
            self.vrfs[sp['name']] = self.drive_data['%s_dep_vrfs' % sp['name']]
        self.zones = self.drive_data['dep_zones']
        self.fwmodes = self.drive_data['dep_fwmodes']

        self.interface = self.interfaces[self.sps[0]['name']][0]
        self.default_vrf = "Default"
        self.non_default_vrf = self.drive_data['all_segments'][0]
        self.static_route_prefix = self.drive_data['static_route_prefix'][0]
        self.mask_32bit = "255.255.255.255"
        self.prefixlength_32bit = "32"
        self.perfv_param_name_tg_intf = self.drive_data['perfv_param_name_tg_intf'][0]
        self.tg_ip = self.tb_params[self.perfv_param_name_tg_intf]
        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")

    def verify_dp_subnet(self, sp, subnet, vrf=None, state=None, nexthop=None, metric=None, community=None):
        if vrf is not None:
            vrf_id = self.get_segment_id(segment=vrf)
            rest_url = RestURL.SUBNETS3_ALL + "/vrfs/" + str(vrf_id)
        else:
            rest_url = RestURL.SUBNETS3_ALL
        subnet_rest = applianceGetBySp(rest_url, sp)
        self.step.genInfo("Subnet info returned for %s on %s" % (vrf, sp['name']))
        self.step.genInfo(subnet_rest)
        subnet_list = [subnet_rest['subnets']['entries'][i]['state']['prefix'] for i in range(len(subnet_rest['subnets']['entries']))]
        self.step.genInfo("subnet_list is %s" % subnet_list)
        subnet_found = 0
        try:
            index = subnet_list.index(subnet)
            subnet_found = 1
            if state != None:
                if subnet_rest['subnets']['entries'][index]['state']['state'] != state:
                    subnet_found = 0
            if metric != None:
                if subnet_rest['subnets']['entries'][index]['state']['metric'] != metric:
                    subnet_found = 0
            if community != None:
                if community not in subnet_rest['subnets']['entries'][index]['state']['community']:
                    subnet_found = 0
        except ValueError:
            subnet_found = 0
        return subnet_found

    def verify_mgmt_route(self, sp, route, vrf=None, nexthop=None, metric=None, community=None):
        if vrf is not None:
            vrf_id = self.get_segment_id(segment=vrf)
            rest_url = RestURL.NETWORK_ROUTES + "/vrfs/" + str(vrf_id)
        else:
            rest_url = RestURL.NETWORK_ROUTES 
        route_rest = applianceGetBySp(rest_url, sp)
        self.step.genInfo("Route info returned for %s on %s" % (vrf, sp['name']))
        self.step.genInfo(route_rest)
        route_list = [route_rest['mgmt'][i]['prefix'] for i in range(len(route_rest['mgmt']))]
        self.step.genInfo("route_list is %s" % route_list)
        route_found = 0
        try:
            index = route_list.index(route)
            route_found = 1
            if metric != None:
                if route_rest['mgmt'][index]['metric'] != metric:
                    route_found = 0
            if nexthop != None:
                if route_rest['mgmt'][index]['nexthop'] != nexthop:
                   route_found = 0
        except ValueError:
            route_found = 0
        return route_found

    def route_leakage(self, spsession, enable=True):
        if enable: 
            spsession.execute("system subnet allow-mgmt-routes")
        else:
            spsession.execute("no system subnet allow-mgmt-routes")
        logging.info("Waiting for 2 seconds")
        time.sleep(2)
 
    def parse_sh_subnet_deb_mod(self, spsession):
        output = spsession.execute("show subnet debug module")
        #result = re.search("allow management \n to leak +:([a-z]+)", output, re.DOTALL)
        #Pattern Change after Show output Change
        result = re.search(".*to leak +:([a-z]+)", output, re.DOTALL)
        retDict = {'route_leakage': result.group(1)}
        return retDict

    def parse_sh_subnet_dump(self, spsession):
        output = spsession.execute("show subnet dump")
        route_table_begins = False
        retDict = {}
        for line in output.split("\n"):
            logging.info(line)
            if not route_table_begins and "Route Table" not in line:
                continue
            elif "Route Table" in line:
                route_table_begins = True
                continue
            result = re.search("(\S+).*flags:([a-zA-Z]+),", line)
            prefix = result.group(1)
            flags = result.group(2)
            retDict[prefix] = {}
            retDict[prefix]['flags'] = flags
        return retDict

    def parse_tunbug_77b(self, spsession, prefix, nexthop, gw_intf):
        output = spsession.execute("tunbug 77b")
        #result = re.search(".*%s via (\S+).*dev (\S+).*flags:(\w+).*" % prefix, output, re.DOTALL)
        result = re.search(".*%s via (\S+) \S+ dev (\S+).*flags:(\w+).*" % prefix, output,
                           re.DOTALL)
        # OLD PATTERN
        # result = re.search("%s via ([0-9\.]+) dev ([a-zA-Z0-9]+) .*flags:([a-zA-Z]+)" % prefix, output, re.DOTALL)
        if result:
            nhop = result.group(1)
            intf = result.group(2)
            flags = result.group(3)
            assert_true(nhop==nexthop, "Nexthop is incorrect, Expected: %s, Actual: %s" % (nexthop, nhop))
            assert_true(intf==gw_intf, "Gateway interface is incorrect, Expected: %s, Actual: %s" % (gw_intf, intf))
            assert_true(flags=='UP', "Expected: UP, Actual: %s" % (flags))
        else:
            assert_true(False, "Entry for added non-default static route is not found in the output of tunbug 77b")

    def parse_tunbug_77j(self, spsession):
        output = spsession.execute("tunbug 77j")
        result = re.search("VRF Name +\| +First Entry +\| +Last Entry +\| +Nentries", output, re.DOTALL)
        assert_true(result, "VRF Route Table not displayed with tunbug 77j command")
        result = re.search("Default +\| +[0-9]+ +\| +[0-9]+ +\| +([0-9]+)", output, re.DOTALL)
        Nentries = result.group(1)
        assert_true(int(Nentries) >= 2, "Number of entries should be atleast 2 for Default vrf, but it is not, Actual: %s" % Nentries)
         
    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
