# Setting up the ACME validation zone

These are your steps to set the zone up again, for a new domain or after losing the project.

## The zone

`cecinestpasundomaine.de` is the zone that answers Let's Encrypt's DNS-01 challenges for three names: `vikunja.dkl.cat`, `zulip.dkl.cat` and `sylve.dkl.cat`.

- **Its project:** it sits alone in a Hetzner project of its own, with a token that reaches nothing else ([CONSTANTS.md](../../imported/infra/CONSTANTS.md), "Certificates"; Vikunja task 138, DNS-01 1/3).
- **The domain:** it carries nothing else (the user, PA-Q84, "use cecinestpasundomaine.de", 18 Nov 02:17).
- **Why it is built this way:** the findings of task 137 explain the design, and what a stolen token could do. They are in src, at `.scratch/prod-architect/research-dns01.md`.

## The steps

Steps 1 to 4 are yours, in the Hetzner Console and at the registrar. Steps 5 to 7 are reads that a seat runs from the agents' jail, once you give it the token.

The seat reads each output as yes or no. It reads a command's error, or an empty DNS answer, as failed, never as no.

1. **Create the project `certificates-acme`** in the Hetzner Console (PA-Q82). It holds the zone and nothing else.
2. **Create the zone `cecinestpasundomaine.de`** in that project:
    - Make it a primary zone, empty, labelled `component=certificates-acme`.
    - Delete every record set the zone holds except NS and SOA, so the domain carries nothing else (the user, PA-Q96, "yes", 18 Nov 21:59).
    - Open its "Name servers" tab, which lists the name servers it answers on ([Hetzner, Updating name servers](https://docs.hetzner.com/networking/dns/getting-started/delegate-to-hetzner/)). They should be `ns1.your-server.de`, `ns3.second-ns.de` and `ns.second-ns.com`.
3. **Have the registrar submit the name servers again,** as step 2 lists them. A change can take up to 48 hours to propagate (the same Hetzner page).
4. **Create a read-write API token** in the project, under Security, API tokens:
    - Put the token in `~/.config/sandbox/acme-zone.token` on the host, with mode 600.
    - Tell the seat that runs steps 5 to 7 that it is there. The token never goes into a repository, a pane or a message.
    - **Set a cost alert** on the project too. It emails you about spending there, though it does not stop the spending.
5. **Read the registry's record:**

    ```sh
    whois -h whois.denic.de cecinestpasundomaine.de
    ```

    It reads yes when it says `Status: connect`, and its `Nserver` lines are exactly the name servers of step 2.

6. **Read the delegation:**

    ```sh
    drill cecinestpasundomaine.de NS
    ```

    It reads yes when the answer lists exactly the name servers of step 2.

7. **Read the project's contents:**

    ```sh
    HCLOUD_TOKEN=$(cat ~/.config/sandbox/acme-zone.token) hcloud all list
    ```

    It reads yes when it lists the zone `cecinestpasundomaine.de` and nothing else. That shows the project holds nothing a stolen token could already be using. Then read the zone's records:

    ```sh
    HCLOUD_TOKEN=$(cat ~/.config/sandbox/acme-zone.token) hcloud zone rrset list cecinestpasundomaine.de
    ```

    It reads yes when it lists the NS and SOA record sets and nothing else.

**If it fails:** you can do each step again. Until the zone answers, no certificate renews. The current certificates stay valid until 18 Feb 2027 for `vikunja`, and 19 Feb 2027 for `zulip`, as architect read them on 27 Nov 2026.
