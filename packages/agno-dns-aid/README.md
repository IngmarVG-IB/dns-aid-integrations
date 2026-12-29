# agno-dns-aid

DNS-AID agent discovery and publishing as [Agno](https://docs.agno.com/) toolkits.

```python
from agno.agent import Agent
from agno_dns_aid import DnsAidDiscoverTool, DnsAidPublishTool

agent = Agent(tools=[DnsAidDiscoverTool(), DnsAidPublishTool(backend_name="route53")])
```

Publishing and unpublishing need a DNS backend. Pass `backend_name`, or set
`DNS_AID_BACKEND`. Discovery needs no credentials.
