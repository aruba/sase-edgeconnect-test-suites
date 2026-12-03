import lab_credentials
from api.common.appliancecli import *
import time,logging
import re

class FlowsCli(object):
    """
    Used to get flows from appliance CLI.
    """

    def getFlows(self, spsession, ports=[]):
        """
        Get active flows from appliance cli.
        If there is matching flows, returns a dict as {"Result": True, "Flows": [{},{},...]}
        If there is no matching flows, returns a dict as {"Result": False, "Message": "No matching flows"}
        """

        spsession.execute("no cli session paging enable")
        output = spsession.execute("show active-flows", timeout=120)

        flows_ret = {}

        flows_ret["Result"] = False
        flows_ret["Flows"] = []

        lines = output.split("\r\n")
        lines = [x for x in lines if "show active-flows" not in x]
        lines_count = len(lines)
        if lines_count <= 1:
            flows_ret["Result"] = False
            flows_ret["Message"] = "No matching flows"
            return flows_ret
        elif lines_count <= 3:
            if "".join(lines[1].split()) == "Totalflows:0" and "".join(lines[0].split()) == "Matchingflows:0":
                flows_ret["Result"] = False
                flows_ret["Message"] = "No matching flows"
                return flows_ret

        num_flows = int(lines[lines_count-1].split(":")[1])
        if num_flows > 100:
            logging.warning("There are %d flows, just display 100."% num_flows)
            flows_ret["Result"] = False
            flows_ret["Message"] = "This function just supports less than 100 flows."
            return flows_ret
        else:
            current = 2     # the first flows data line
            flows = []
            while current < lines_count:
                flow_data = []
                if len(lines[current].split()[6]) <= 22:
                    data_lens = [len(x) for x in lines[current-1].split()]
                    pos=0
                    for data_len in data_lens:
                        flow_data.append(lines[current][pos:data_len+pos].strip())
                        pos = pos + data_len + 1
                else:
                    flow_data = lines[current].split()

                protocol = lines[current+2].split(": ")
                if protocol[1].strip().split()[0] != "https" and flow_data[6].lower() not in ["error", "deleted"] and (not ports or str(flow_data[1]) in ports or str(flow_data[3]) in ports):
                    flow = {}
                    i = 0
                    flow["ip1"]    = flow_data[i]; i += 1
                    flow["port1"]  = flow_data[i]; i += 1
                    flow["ip2"]    = flow_data[i]; i += 1
                    flow["port2"]  = flow_data[i]; i += 1
                    if compareApplianceVersion(spsession, '9.0.1'):
                        flow["SVRF"]   = flow_data[i]; i += 1
                        flow["DVRF"]   = flow_data[i]; i += 1
                    flow["tunnel"] = flow_data[i]; i += 1
                    if not compareApplianceVersion(spsession, (lab_credentials.get('ip_0422'))):
                        flow["cifs"]   = flow_data[i]; i += 1
                    flow["ssl"]    = flow_data[i]; i += 1
                    flow["srdf"]   = flow_data[i]; i += 1
                    if not compareApplianceVersion(spsession, (lab_credentials.get('ip_0402'))):
                        flow["citrix"] = flow_data[i]; i += 1
                    flow["iscsi"]  = flow_data[i]; i += 1
                    flow["tcp"]    = flow_data[i]; i += 1
                    flow["uptime"] = flow_data[i]; i += 1
                    flow["protocol"] = protocol[2].strip()
                    flows.append(flow)
                current += 9

            flows_ret["Result"] = True
            flows_ret["Flows"] = flows

        return flows_ret

    def verifyFlowsCount(self, spsession, expected, loops=30, interval=10, ports=[], src_ip=None, dst_ip=None):
        # Verify Flows count is consistent with "expected"(expected number) in specified loops.
        # In every loop, print the current flows
        # Below variables should be defined in test case
        # self.other_app: 'no' - current appliance, 'yes' - another appliance
        # return self.flows: get flows that satisfy with the expected count
        for i in range(loops):
            self.flows = self.getFlows(spsession, ports)
            if expected == 0 and self.flows['Result'] == False:
                return True
            if src_ip != None and dst_ip != None:
                self.flows['Flows'] = [x for x in self.flows['Flows'] if sorted([src_ip, dst_ip]) == sorted([x['ip1'], x['ip2']])]
            logging.info("---------Loop %s: %s." % (i+1,self.flows["Flows"]))
            logging.info(len(self.flows["Flows"]))
            if len(self.flows["Flows"]) == expected:
                return True
            time.sleep(interval)
        return False

    def get_Flows(self, spsession, ports=[]):
        """
        Get active flows from appliance cli.
        If there is matching flows, returns a dict as {"Result": True, "Flows": [{},{},...]}
        If there is no matching flows, returns a dict as {"Result": False, "Message": "No matching flows"}
        """

        spsession.execute("no cli session paging enable")
        output = spsession.execute("show active-flows", timeout=120)

        flows_ret = {}

        flows_ret["Result"] = False
        flows_ret["Flows"] = []

        lines = output.split("\r\n")
        lines = [x for x in lines if "show active-flows" not in x]
        lines_count = len(lines)
        if lines_count <= 1:
            flows_ret["Result"] = False
            flows_ret["Message"] = "No matching flows"
            return flows_ret
        elif lines_count <= 3:
            if "".join(lines[1].split()) == "Totalflows:0" and "".join(lines[0].split()) == "Matchingflows:0":
                flows_ret["Result"] = False
                flows_ret["Message"] = "No matching flows"
                return flows_ret

        num_flows = int(lines[lines_count-1].split(":")[1])
        if num_flows > 100:
            logging.warning("There are %d flows, just display 100."% num_flows)
            flows_ret["Result"] = False
            flows_ret["Message"] = "This function just supports less than 100 flows."
            return flows_ret
        else:
            current = 0  # the first flows data line
            data_flow = False
            flows = []
            while current < len(lines):
                if lines[current].startswith("---"):
                    data_flow = True
                    current = current + 1
                    continue

                if data_flow:
                    flow_data = []
                    ln = re.split("[\s]+", lines[current])
                    for data in ln:
                        flow_data.append(data)
                    data_flow = False

                    protocol = lines[current+2].split(": ")
                    if protocol[1].strip().split()[0] != "https" and flow_data[4].lower() not in ["error", "deleted"] and (not ports or str(flow_data[1]) in ports or str(flow_data[3]) in ports):
                        flow = {}
                        i = 0
                        flow["ip1"]    = flow_data[i]; i += 1
                        flow["port1"]  = flow_data[i]; i += 1
                        flow["ip2"]    = flow_data[i]; i += 1
                        flow["port2"]  = flow_data[i]; i += 1
                        if compareApplianceVersion(spsession, '9.0.1'):
                            flow["SVRF"]   = flow_data[i]; i += 1
                            flow["DVRF"]   = flow_data[i]; i += 1
                        flow["tunnel"] = flow_data[i]; i += 1
                        if not compareApplianceVersion(spsession, (lab_credentials.get('ip_0422'))):
                            flow["cifs"]   = flow_data[i]; i += 1
                        flow["ssl"]    = flow_data[i]; i += 1
                        flow["srdf"]   = flow_data[i]; i += 1
                        if not compareApplianceVersion(spsession, (lab_credentials.get('ip_0402'))):
                            flow["citrix"] = flow_data[i]; i += 1
                        flow["iscsi"]  = flow_data[i]; i += 1
                        flow["tcp"]    = flow_data[i]; i += 1
                        flow["uptime"] = flow_data[i]; i += 1
                        flow["protocol"] = protocol[2].strip()
                        flows.append(flow)
                current += 1

            flows_ret["Result"] = True
            flows_ret["Flows"] = flows

        return flows_ret
