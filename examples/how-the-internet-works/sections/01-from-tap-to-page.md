---
title: From tap to page
question: You type an address, and a page appears. What happened in between?
checked: December 2026
break_before: Practice questions, One-page recap
---

## 0. Start from something that already works

You want a book from a shop in another city. You know the shop’s name, but the post office needs a street address, so you look it up. You write a letter with the shop’s address on the front and your own on the back. The letter passes through several sorting offices. None of them knows the whole route; each one only knows where to send it next. A few days later the book comes back.

Opening a web page works in much the same way, in well under a second. You type `example.com` on your phone. The phone looks up an address, sends a small request, and a page comes back. This lesson follows that one request from your thumb to the page.

## 1. The problem

The page is stored on a **server**: a computer whose job is to wait for requests and answer them. It is an ordinary kind of computer, usually kept with many others in a **data centre**, a building with steady power, cooling and fast connections.

Your phone and that server have never met, and that leaves five problems:

- No wire runs directly from one to the other.
- You know a name, but machines need an address.
- Millions of other people are using the same lines.
- Some of what is sent gets lost on the way.
- Strangers own the equipment in the middle, and they could read or change what passes.

## 2. Build it yourself first

Imagine there is no internet, and you have to invent it.

**Join two computers.** Run a cable between them and send signals. This works for two. For a whole house, running a cable between every pair soon becomes a mess.

**Put a box in the middle.** Every device connects to one box, and the box passes messages on. Now you have a **network**: devices joined so that they can send each other data.

**Join the networks.** Your neighbour has a network too. Connect your box to theirs, and theirs to the next. A box that passes messages from one network towards another is a **router**. For this to work, every device needs an address, and every message must carry the address it is going to.

**Share the lines.** One huge film would block a line for everybody else. So cut everything into small pieces and let the pieces take turns.

**Repair and protect.** Pieces go missing, so number them and send again any that do not arrive. Strangers carry them, so lock the contents.

You have just invented the main parts of the internet. The word itself is short for a network of networks. Nobody owns all of it.

**The one idea to keep:** The internet only tries to pass small, addressed pieces of data from one network to the next. Names, order and secrecy are added on top.

## 3. Everything in this section

Here is the whole trip. The rest of the lesson walks along it from left to right.

<figure><svg viewBox="0 0 720 236" xmlns="http://www.w3.org/2000/svg" font-size="14" fill="var(--ink)">
<defs><marker id="a-ink" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0.5L7.5 4L0 7.5Z" fill="var(--ink)"/></marker><marker id="a-accent" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0.5L7.5 4L0 7.5Z" fill="var(--accent)"/></marker></defs>
<text x="135.0" y="16" font-size="13" font-weight="500" fill="var(--muted)" text-anchor="middle">your home</text>
<line x1="4" y1="28" x2="266" y2="28" stroke="var(--rule)" stroke-width="1.5"/>
<text x="435.0" y="16" font-size="13" font-weight="500" fill="var(--muted)" text-anchor="middle">companies that carry data</text>
<line x1="304" y1="28" x2="566" y2="28" stroke="var(--rule)" stroke-width="1.5"/>
<text x="660.0" y="16" font-size="13" font-weight="500" fill="var(--muted)" text-anchor="middle">a data centre</text>
<line x1="604" y1="28" x2="716" y2="28" stroke="var(--rule)" stroke-width="1.5"/>
<rect x="4" y="48" width="112" height="68" rx="6" fill="var(--tint-blue)" stroke="var(--blue)" stroke-width="1.5"/>
<text x="60.0" y="78" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="middle">Your phone</text>
<text x="60.0" y="99" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="middle">192.0.2.23</text>
<text x="60.0" y="140" font-size="12.5" font-weight="400" fill="var(--muted)" text-anchor="middle">asks for</text>
<text x="60.0" y="157" font-size="12.5" font-weight="400" fill="var(--muted)" text-anchor="middle">the page</text>
<rect x="154" y="48" width="112" height="68" rx="6" fill="var(--paper)" stroke="var(--ink)" stroke-width="1.5"/>
<text x="210.0" y="78" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="middle">Home router</text>
<text x="210.0" y="99" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="middle">192.0.2.1</text>
<text x="210.0" y="140" font-size="12.5" font-weight="400" fill="var(--muted)" text-anchor="middle">joins your home</text>
<text x="210.0" y="157" font-size="12.5" font-weight="400" fill="var(--muted)" text-anchor="middle">to the outside</text>
<rect x="304" y="48" width="112" height="68" rx="6" fill="var(--paper)" stroke="var(--ink)" stroke-width="1.5"/>
<text x="360.0" y="87" font-size="13.5" font-weight="600" fill="var(--ink)" text-anchor="middle">Your provider</text>
<text x="360.0" y="140" font-size="12.5" font-weight="400" fill="var(--muted)" text-anchor="middle">carries you</text>
<text x="360.0" y="157" font-size="12.5" font-weight="400" fill="var(--muted)" text-anchor="middle">to the rest</text>
<rect x="454" y="48" width="112" height="68" rx="6" fill="var(--paper)" stroke="var(--ink)" stroke-width="1.5"/>
<text x="510.0" y="87" font-size="13.5" font-weight="600" fill="var(--ink)" text-anchor="middle">Other networks</text>
<text x="510.0" y="140" font-size="12.5" font-weight="400" fill="var(--muted)" text-anchor="middle">pass it along,</text>
<text x="510.0" y="157" font-size="12.5" font-weight="400" fill="var(--muted)" text-anchor="middle">often under a sea</text>
<rect x="604" y="48" width="112" height="68" rx="6" fill="var(--tint-accent)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="660.0" y="78" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="middle">The server</text>
<text x="660.0" y="99" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="middle">203.0.113.80</text>
<text x="660.0" y="140" font-size="12.5" font-weight="400" fill="var(--muted)" text-anchor="middle">keeps the page</text>
<text x="660.0" y="157" font-size="12.5" font-weight="400" fill="var(--muted)" text-anchor="middle">and sends it</text>
<line x1="121" y1="82" x2="149" y2="82" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#a-ink)"/>
<line x1="271" y1="82" x2="299" y2="82" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#a-ink)"/>
<line x1="421" y1="82" x2="449" y2="82" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#a-ink)"/>
<line x1="571" y1="82" x2="599" y2="82" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#a-ink)"/>
<polyline points="660,176 660,204 60,204 60,179" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#a-accent)"/>
<text x="360" y="226" font-size="13" font-weight="500" fill="var(--accent)" text-anchor="middle">the page comes back in small pieces</text>
</svg><figcaption>The whole trip. The numbers are addresses, explained next.</figcaption></figure>

### 3.1 Your phone and the router at home

**Wi-Fi** is a way to send data by radio over a short distance. It links your phone to the router in your home. Wi-Fi is only this first step: you can have perfect Wi-Fi and no internet, if the line leaving your home is broken.

When the phone joins, the router normally gives it an **IP address**: the number that says where a device can be reached. IP stands for Internet Protocol, and a **protocol** is an agreed set of rules for talking. Our phone gets `192.0.2.23`. The router also tells it two more things: “send anything for the outside world to me”, and “ask this machine when you need to look up a name”.

An address in this older style, called IPv4, is four numbers from 0 to 255. That allows about 4.3 billion addresses, too few for all the devices in the world. A newer style, IPv6, has vastly more. Both are in use today.

> **Good to know:** The addresses in this lesson come from ranges reserved for teaching, so they belong to nobody. In a real home, your phone’s address will often start with `192.168.` or `10.`

### 3.2 Your provider, and one address for the whole home

The line out of your home goes to your **internet provider**, the company you pay to connect you to everyone else. The provider commonly gives your home one outside address. Ours is `198.51.100.7`.

But a home has many devices. If they all share one outside address, how does a reply find the right one? The router writes a number on each conversation, called a **port**, and notes which device it belongs to. When a reply comes back to port 40001, the router checks its table and hands it to the phone.

<figure><svg viewBox="0 0 720 236" xmlns="http://www.w3.org/2000/svg" font-size="14" fill="var(--ink)">
<defs><marker id="a-ink" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0.5L7.5 4L0 7.5Z" fill="var(--ink)"/></marker></defs>
<rect x="4" y="40" width="150" height="60" rx="6" fill="var(--tint-blue)" stroke="var(--blue)" stroke-width="1.5"/>
<text x="79" y="66" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="middle">Phone</text>
<text x="79" y="86" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="middle">192.0.2.23</text>
<rect x="4" y="136" width="150" height="60" rx="6" fill="var(--tint-blue)" stroke="var(--blue)" stroke-width="1.5"/>
<text x="79" y="162" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="middle">Laptop</text>
<text x="79" y="182" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="middle">192.0.2.24</text>
<rect x="214" y="4" width="276" height="228" rx="6" fill="var(--paper)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="352" y="34" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="middle">Home router</text>
<text x="352" y="54" font-size="13" font-weight="400" fill="var(--muted)" text-anchor="middle">keeps a small table</text>
<rect x="234" y="74" width="236" height="44" rx="6" fill="var(--tint-accent)" stroke="var(--rule)" stroke-width="1.5"/>
<text x="250" y="101" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="start">reply to 40001</text>
<text x="454" y="101" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="end">to phone</text>
<rect x="234" y="130" width="236" height="44" rx="6" fill="var(--tint-accent)" stroke="var(--rule)" stroke-width="1.5"/>
<text x="250" y="157" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="start">reply to 40002</text>
<text x="454" y="157" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="end">to laptop</text>
<text x="352" y="206" font-size="13" font-weight="500" fill="var(--accent)" text-anchor="middle">outside address: 198.51.100.7</text>
<line x1="159" y1="70" x2="209" y2="70" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#a-ink)"/>
<line x1="159" y1="166" x2="209" y2="166" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#a-ink)"/>
<rect x="550" y="74" width="166" height="100" rx="6" fill="var(--sand)" stroke="var(--ink)" stroke-width="1.5"/>
<text x="633" y="104" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="middle">The internet</text>
<text x="633" y="130" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="middle">sees one address:</text>
<text x="633" y="151" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="middle">198.51.100.7</text>
<line x1="495" y1="124" x2="545" y2="124" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#a-ink)"/>
</svg><figcaption>Two devices share one outside address. The router’s table tells it who gets each reply.</figcaption></figure>

Think of an office with one street address. The port is the desk number, and the router is the person at reception who knows who sits where.

### 3.3 Turning the name into an address

The phone knows the name `example.com`. It needs the server’s IP address. The system that turns one into the other is **DNS**, the Domain Name System. It works like a phone book, but no single machine holds the whole book.

Your phone asks a helper called a **resolver**, often run by your provider. If the resolver does not know, it asks three kinds of server in turn, and reads the name from right to left:

1. A **root server** knows who looks after each ending, such as `.com`.
2. A **.com server** knows who looks after `example.com`.
3. The server that looks after `example.com` knows the actual address.

<figure><svg viewBox="0 0 720 280" xmlns="http://www.w3.org/2000/svg" font-size="14" fill="var(--ink)">
<defs><marker id="a-ink" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0.5L7.5 4L0 7.5Z" fill="var(--ink)"/></marker><marker id="a-accent" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0.5L7.5 4L0 7.5Z" fill="var(--accent)"/></marker></defs>
<rect x="4" y="110" width="112" height="60" rx="6" fill="var(--tint-blue)" stroke="var(--blue)" stroke-width="1.5"/>
<text x="60" y="145" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="middle">Your phone</text>
<rect x="240" y="4" width="130" height="272" rx="6" fill="var(--tint-accent)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="305" y="136" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="middle">Resolver</text>
<text x="305" y="156" font-size="13" font-weight="400" fill="var(--muted)" text-anchor="middle">does the asking</text>
<rect x="550" y="4" width="166" height="60" rx="6" fill="var(--paper)" stroke="var(--ink)" stroke-width="1.5"/>
<text x="633" y="30" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="middle">Root server</text>
<text x="633" y="50" font-size="13" font-weight="400" fill="var(--muted)" text-anchor="middle">knows .com</text>
<rect x="550" y="110" width="166" height="60" rx="6" fill="var(--paper)" stroke="var(--ink)" stroke-width="1.5"/>
<text x="633" y="136" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="middle">.com server</text>
<text x="633" y="156" font-size="13" font-weight="400" fill="var(--muted)" text-anchor="middle">knows example.com</text>
<rect x="550" y="216" width="166" height="60" rx="6" fill="var(--paper)" stroke="var(--ink)" stroke-width="1.5"/>
<text x="633" y="242" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="middle">example.com’s server</text>
<text x="633" y="262" font-size="13" font-weight="400" fill="var(--muted)" text-anchor="middle">knows the answer</text>
<text x="178" y="118" font-size="12.5" font-weight="400" fill="var(--ink)" text-anchor="middle">1 · example.com?</text>
<line x1="121" y1="128" x2="235" y2="128" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#a-ink)"/>
<line x1="235" y1="152" x2="121" y2="152" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#a-accent)"/>
<text x="178" y="172" font-size="12.5" font-weight="500" fill="var(--accent)" text-anchor="middle">8 · 203.0.113.80</text>
<text x="460" y="14" font-size="12.5" font-weight="400" fill="var(--ink)" text-anchor="middle">2 · example.com?</text>
<line x1="375" y1="22" x2="545" y2="22" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#a-ink)"/>
<line x1="545" y1="44" x2="375" y2="44" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#a-accent)"/>
<text x="460" y="62" font-size="12.5" font-weight="500" fill="var(--accent)" text-anchor="middle">3 · ask the .com servers</text>
<text x="460" y="120" font-size="12.5" font-weight="400" fill="var(--ink)" text-anchor="middle">4 · example.com?</text>
<line x1="375" y1="128" x2="545" y2="128" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#a-ink)"/>
<line x1="545" y1="150" x2="375" y2="150" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#a-accent)"/>
<text x="460" y="168" font-size="12.5" font-weight="500" fill="var(--accent)" text-anchor="middle">5 · ask example.com’s server</text>
<text x="460" y="226" font-size="12.5" font-weight="400" fill="var(--ink)" text-anchor="middle">6 · example.com?</text>
<line x1="375" y1="234" x2="545" y2="234" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#a-ink)"/>
<line x1="545" y1="256" x2="375" y2="256" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#a-accent)"/>
<text x="460" y="274" font-size="12.5" font-weight="500" fill="var(--accent)" text-anchor="middle">7 · it is 203.0.113.80</text>
</svg><figcaption>A full lookup. The phone asks once, and the resolver does the rest.</figcaption></figure>

Doing this every time would be slow, so answers are remembered for a while. A stored copy kept close by for next time is a **cache**. Each answer carries a time limit that says how long it may be kept. That is why, when a site moves to a new address, some people reach the old one until their copy runs out.

### 3.4 Small pieces, passed hand to hand

Now the phone can send. Everything it sends or receives travels as **packets**: small pieces of data, each with the sender’s and receiver’s addresses on the front.

How small? Data is counted in **bytes**; one byte is about one letter of plain English. On most home and office networks a packet can be up to 1,500 bytes. At least 40 of those are normally used for addresses and other labels, which leaves up to 1,460 for the page itself. So a page of 5,000 bytes needs four packets: three full ones and a last one of 620.

Each router on the way reads the address, looks at its own list of directions, and passes the packet to the next router. This is **routing**. No router plans the whole trip, and two packets from the same page may take different paths. If a cable is cut, the routers tell each other, and later packets go around the break when another way exists.

> **In plain words:** A packet is like a postcard, and each router is a sorting office. The office reads the address and picks the next office, and that is all it does. Precisely: a router forwards each packet on its own, towards its destination address, and does not promise that it will arrive. The picture stops there: real post offices rarely throw cards away, but a busy router does.

### 3.5 Distance is real

There is no cloud up in the sky here. Between continents, nearly all data travels through **undersea cables**, which hold thin strands of glass called optical fibre. Flashes of light carry the data. The ITU, the United Nations agency for digital technologies, puts the share at about 99% of international traffic.

Light in glass covers about 200,000 kilometres each second. That is fast, but you can feel it. Suppose our server is 8,000 km of cable away:

- One way: 8,000 ÷ 200,000 = 0.04 seconds, or 40 **milliseconds** (ms). A millisecond is a thousandth of a second.
- There and back, called a **round trip**: 80 ms.

No faster phone can shorten that. The fix is to move the page closer. Many sites keep copies in many cities, and at 100 km of cable a round trip takes about 1 ms.

### 3.6 Making sure all of it arrives

Packets may be lost, or arrive out of order. **TCP**, the Transmission Control Protocol, is the set of rules the phone and the server use to fix that.

They first greet each other, to check that both can send and hear. Then the data is numbered. The receiver reports what has arrived, and the sender sends again whatever goes unconfirmed. The routers in the middle do none of this. The work is done at the two ends.

<figure><svg viewBox="0 0 720 390" xmlns="http://www.w3.org/2000/svg" font-size="14" fill="var(--ink)">
<defs><marker id="a-ink" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0.5L7.5 4L0 7.5Z" fill="var(--ink)"/></marker></defs>
<rect x="140" y="4" width="576" height="40" rx="6" fill="var(--sand)" stroke="var(--ink)" stroke-width="1.5"/>
<text x="428" y="29" font-size="14" font-weight="400" fill="var(--ink)" text-anchor="middle">5,000 bytes of page</text>
<text x="4" y="29" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="start">The page</text>
<rect x="140" y="76" width="132" height="58" rx="6" fill="var(--paper)" stroke="var(--accent)" stroke-width="1.5"/>
<path d="M140 102V82a6 6 0 0 1 6 -6H266a6 6 0 0 1 6 6V102Z" fill="var(--tint-accent)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="206" y="94" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="middle">piece 1 of 4</text>
<text x="206" y="122" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="middle">1,460 bytes</text>
<rect x="288" y="76" width="132" height="58" rx="6" fill="var(--paper)" stroke="var(--accent)" stroke-width="1.5"/>
<path d="M288 102V82a6 6 0 0 1 6 -6H414a6 6 0 0 1 6 6V102Z" fill="var(--tint-accent)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="354" y="94" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="middle">piece 2 of 4</text>
<text x="354" y="122" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="middle">1,460 bytes</text>
<rect x="436" y="76" width="132" height="58" rx="6" fill="var(--paper)" stroke="var(--accent)" stroke-width="1.5"/>
<path d="M436 102V82a6 6 0 0 1 6 -6H562a6 6 0 0 1 6 6V102Z" fill="var(--tint-accent)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="502" y="94" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="middle">piece 3 of 4</text>
<text x="502" y="122" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="middle">1,460 bytes</text>
<rect x="584" y="76" width="132" height="58" rx="6" fill="var(--paper)" stroke="var(--accent)" stroke-width="1.5"/>
<path d="M584 102V82a6 6 0 0 1 6 -6H710a6 6 0 0 1 6 6V102Z" fill="var(--tint-accent)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="650" y="94" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="middle">piece 4 of 4</text>
<text x="650" y="122" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="middle">620 bytes</text>
<text x="4" y="101" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="start">Sent</text>
<text x="4" y="119" font-size="12.5" font-weight="400" fill="var(--muted)" text-anchor="start">four packets</text>
<rect x="140" y="166" width="132" height="58" rx="6" fill="var(--paper)" stroke="var(--accent)" stroke-width="1.5"/>
<path d="M140 192V172a6 6 0 0 1 6 -6H266a6 6 0 0 1 6 6V192Z" fill="var(--tint-accent)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="206" y="184" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="middle">piece 1 of 4</text>
<text x="206" y="212" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="middle">1,460 bytes</text>
<rect x="288" y="166" width="132" height="58" rx="6" fill="var(--paper)" stroke="var(--accent)" stroke-width="1.5"/>
<path d="M288 192V172a6 6 0 0 1 6 -6H414a6 6 0 0 1 6 6V192Z" fill="var(--tint-accent)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="354" y="184" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="middle">piece 2 of 4</text>
<text x="354" y="212" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="middle">1,460 bytes</text>
<rect x="436" y="166" width="132" height="58" rx="6" fill="var(--tint-red)" stroke="var(--red)" stroke-width="1.5" stroke-dasharray="5 4"/>
<text x="502" y="200" font-size="13" font-weight="600" fill="var(--red)" text-anchor="middle">3 is lost</text>
<rect x="584" y="166" width="132" height="58" rx="6" fill="var(--paper)" stroke="var(--accent)" stroke-width="1.5"/>
<path d="M584 192V172a6 6 0 0 1 6 -6H710a6 6 0 0 1 6 6V192Z" fill="var(--tint-accent)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="650" y="184" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="middle">piece 4 of 4</text>
<text x="650" y="212" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="middle">620 bytes</text>
<text x="4" y="191" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="start">Arrived</text>
<text x="4" y="209" font-size="12.5" font-weight="400" fill="var(--muted)" text-anchor="start">three packets</text>
<rect x="436" y="256" width="132" height="58" rx="6" fill="var(--paper)" stroke="var(--green)" stroke-width="1.5"/>
<path d="M436 282V262a6 6 0 0 1 6 -6H562a6 6 0 0 1 6 6V282Z" fill="var(--tint-green)" stroke="var(--green)" stroke-width="1.5"/>
<text x="502" y="274" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="middle">piece 3 of 4</text>
<text x="502" y="302" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="middle">1,460 bytes</text>
<text x="4" y="281" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="start">Sent again</text>
<text x="4" y="299" font-size="12.5" font-weight="400" fill="var(--muted)" text-anchor="start">only what is missing</text>
<rect x="140" y="346" width="576" height="40" rx="6" fill="var(--tint-green)" stroke="var(--green)" stroke-width="1.5"/>
<text x="428" y="371" font-size="14" font-weight="400" fill="var(--ink)" text-anchor="middle">5,000 bytes, complete and in order</text>
<text x="4" y="371" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="start">The browser gets</text>
</svg><figcaption>Piece 3 goes missing and is sent again. The browser never sees the gap. (TCP really numbers every byte; whole pieces are easier to picture.)</figcaption></figure>

### 3.7 Locking the conversation

A postcard can be read by anyone who handles it. The **S** in **HTTPS** stands for secure. HTTP is the set of rules for asking for a page and answering; HTTPS is the same conversation inside a lock. The lock is a protocol called **TLS**, and it does three jobs:

- **Secret:** the contents are scrambled, so that only the two ends can read them. This is **encryption**. To unscramble them you need a secret number, the **key**. Each end sends the other a number and keeps a second number to itself. From these, both ends work out the same key. A stranger who sees only the two numbers that were sent cannot.
- **Unchanged:** if anyone alters the data on the way, the other end notices.
- **Really them:** the server shows a **certificate**, a digital identity card for its name, signed by an organisation your phone already trusts.

> **Watch out:** The lock proves you are talking to the owner of that name, in private. It does not prove that the owner is honest. A cheat can get a certificate for a name of their own, so read the name itself with care.

### 3.8 The server answers

With the line open and locked, the phone sends the real request. In words: “Please give me the front page of example.com.” The server finds the page or builds it, and replies with a **status code**, a number that sums up the result, followed by the page.

You have probably met one already. `200` means all is well. `404` means the server was reached but has no such page. Codes that start with 5 mean the server itself had trouble.

Now count the trips. Each round trip to our server takes 80 ms:

<figure><svg viewBox="0 0 720 364" xmlns="http://www.w3.org/2000/svg" font-size="14" fill="var(--ink)">
<defs><marker id="a-ink" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0.5L7.5 4L0 7.5Z" fill="var(--ink)"/></marker><marker id="a-accent" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0.5L7.5 4L0 7.5Z" fill="var(--accent)"/></marker></defs>
<text x="200" y="18" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="middle">Your phone</text>
<text x="540" y="18" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="middle">Server</text>
<rect x="4" y="32" width="712" height="104" rx="6" fill="var(--tint-accent)"/>
<text x="22" y="80" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="start">Connect</text>
<text x="22" y="100" font-size="13" font-weight="400" fill="var(--muted)" text-anchor="start">TCP</text>
<line x1="204" y1="60" x2="536" y2="78" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#a-ink)"/>
<text x="370" y="56" font-size="13" font-weight="500" fill="var(--ink)" text-anchor="middle">Can we talk?</text>
<line x1="536" y1="98" x2="204" y2="116" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#a-accent)"/>
<text x="370" y="94" font-size="13" font-weight="500" fill="var(--accent)" text-anchor="middle">Yes. Can you hear me?</text>
<text x="698" y="80" font-size="13" font-weight="400" fill="var(--muted)" text-anchor="end">1 round trip</text>
<text x="698" y="100" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="end">80 ms</text>
<rect x="4" y="144" width="712" height="104" rx="6" fill="var(--sand)"/>
<text x="22" y="192" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="start">Lock</text>
<text x="22" y="212" font-size="13" font-weight="400" fill="var(--muted)" text-anchor="start">TLS</text>
<line x1="204" y1="172" x2="536" y2="190" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#a-ink)"/>
<text x="370" y="168" font-size="13" font-weight="500" fill="var(--ink)" text-anchor="middle">Hello, here is my number for the key</text>
<line x1="536" y1="210" x2="204" y2="228" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#a-accent)"/>
<text x="370" y="206" font-size="13" font-weight="500" fill="var(--accent)" text-anchor="middle">My number, and my certificate</text>
<text x="698" y="192" font-size="13" font-weight="400" fill="var(--muted)" text-anchor="end">1 round trip</text>
<text x="698" y="212" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="end">80 ms</text>
<rect x="4" y="256" width="712" height="104" rx="6" fill="var(--tint-accent)"/>
<text x="22" y="304" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="start">Ask</text>
<text x="22" y="324" font-size="13" font-weight="400" fill="var(--muted)" text-anchor="start">HTTP</text>
<line x1="204" y1="284" x2="536" y2="302" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#a-ink)"/>
<text x="370" y="280" font-size="13" font-weight="500" fill="var(--ink)" text-anchor="middle">Please send the page</text>
<line x1="536" y1="322" x2="204" y2="340" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#a-accent)"/>
<text x="370" y="318" font-size="13" font-weight="500" fill="var(--accent)" text-anchor="middle">200 OK, here it is</text>
<text x="698" y="304" font-size="13" font-weight="400" fill="var(--muted)" text-anchor="end">1 round trip</text>
<text x="698" y="324" font-size="14" font-weight="600" fill="var(--ink)" text-anchor="end">80 ms</text>
<line x1="200" y1="32" x2="200" y2="360" stroke="var(--ink)" stroke-width="1.5"/>
<line x1="540" y1="32" x2="540" y2="360" stroke="var(--ink)" stroke-width="1.5"/>
</svg><figcaption>Three round trips before the page starts to arrive: 3 × 80 = 240 ms, plus the name lookup.</figcaption></figure>

A server 100 km away would need about 3 ms for the same three trips. This is why distance matters so much. A newer version, HTTP/3, uses a different set of rules called QUIC in place of TCP, and does the greeting and the locking together to save a trip.

### 3.9 The browser draws the page

What arrives is not a picture. It is text with instructions, written in **HTML**, the language that says what each part of a page is: a title, a paragraph, an image. A second language, **CSS**, says how it should look. A third, **JavaScript**, lets the page react to you.

Your **browser**, the app that opens web pages, turns the text into a tree of parts, works out the size and place of each, and paints them as **pixels**, the tiny dots that make up a screen.

<figure><svg viewBox="0 0 720 190" xmlns="http://www.w3.org/2000/svg" font-size="14" fill="var(--ink)">
<defs><marker id="a-ink" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0.5L7.5 4L0 7.5Z" fill="var(--ink)"/></marker></defs>
<rect x="4" y="4" width="154" height="150" rx="6" fill="var(--paper)" stroke="var(--ink)" stroke-width="1.5"/>
<text x="81" y="180" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="middle">1 · Text arrives</text>
<line x1="163" y1="79" x2="185" y2="79" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#a-ink)"/>
<rect x="190" y="4" width="154" height="150" rx="6" fill="var(--paper)" stroke="var(--ink)" stroke-width="1.5"/>
<text x="267" y="180" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="middle">2 · It becomes a tree</text>
<line x1="349" y1="79" x2="371" y2="79" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#a-ink)"/>
<rect x="376" y="4" width="154" height="150" rx="6" fill="var(--paper)" stroke="var(--ink)" stroke-width="1.5"/>
<text x="453" y="180" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="middle">3 · Boxes get places</text>
<line x1="535" y1="79" x2="557" y2="79" stroke="var(--ink)" stroke-width="1.5" marker-end="url(#a-ink)"/>
<rect x="562" y="4" width="154" height="150" rx="6" fill="var(--paper)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="639" y="180" font-size="13" font-weight="600" fill="var(--ink)" text-anchor="middle">4 · Pixels are painted</text>
<text x="18" y="48" font-size="12.5" font-weight="400" fill="var(--ink)" text-anchor="start" font-family="Menlo, Consolas, monospace">&lt;h1&gt;Hello&lt;/h1&gt;</text>
<text x="18" y="78" font-size="12.5" font-weight="400" fill="var(--ink)" text-anchor="start" font-family="Menlo, Consolas, monospace">&lt;p&gt;Welcome&lt;/p&gt;</text>
<text x="18" y="108" font-size="12.5" font-weight="400" fill="var(--ink)" text-anchor="start" font-family="Menlo, Consolas, monospace">&lt;img ...&gt;</text>
<rect x="237" y="20" width="60" height="28" rx="6" fill="var(--sand)" stroke="var(--ink)" stroke-width="1.5"/>
<text x="267" y="39" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="middle">page</text>
<path d="M267 48V74M221 98V74H313V98" fill="none" stroke="var(--ink)" stroke-width="1.5"/>
<line x1="267" y1="74" x2="267" y2="98" stroke="var(--ink)" stroke-width="1.5"/>
<rect x="201" y="98" width="40" height="28" rx="6" fill="var(--tint-accent)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="221" y="117" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="middle">title</text>
<rect x="247" y="98" width="40" height="28" rx="6" fill="var(--tint-accent)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="267" y="117" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="middle">text</text>
<rect x="293" y="98" width="40" height="28" rx="6" fill="var(--tint-accent)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="313" y="117" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="middle">pic</text>
<rect x="394" y="20" width="118" height="24" rx="6" fill="var(--paper)" stroke="var(--blue)" stroke-width="1.5" stroke-dasharray="4 3"/>
<rect x="394" y="54" width="118" height="16" rx="6" fill="var(--paper)" stroke="var(--blue)" stroke-width="1.5" stroke-dasharray="4 3"/>
<rect x="394" y="80" width="118" height="56" rx="6" fill="var(--paper)" stroke="var(--blue)" stroke-width="1.5" stroke-dasharray="4 3"/>
<text x="580" y="40" font-size="20" font-weight="600" fill="var(--ink)" text-anchor="start">Hello</text>
<text x="580" y="67" font-size="13" font-weight="400" fill="var(--ink)" text-anchor="start">Welcome</text>
<rect x="580" y="80" width="118" height="56" fill="var(--tint-blue)"/><circle cx="676" cy="98" r="8" fill="var(--sand)"/><path d="M580 136L616 100L642 124L658 110L684 136Z" fill="var(--blue)"/>
</svg><figcaption>From text to pixels. The browser can start before everything has arrived.</figcaption></figure>

The page may also name other files, such as pictures. Each is a new request, sometimes to a new server with its own name to look up. That is why text often shows first and pictures drop in later.

### 3.10 What breaks, and where

When a page will not open, each step fails in its own way. Read the table from the top and you have a method for finding the fault.

| Step | If it breaks, you may see | A quick test |
|---|---|---|
| Wi-Fi | No Wi-Fi sign; nothing opens | Move closer to the router |
| Provider | Wi-Fi looks fine; nothing opens | Try mobile data |
| DNS | “Server not found” | Try another site, check the spelling |
| A cable or route | Some far sites slow or missing | Try a site hosted nearby |
| HTTPS | A warning about the certificate | Check your phone’s date; do not click past it |
| Server | A code such as 500 or 503 | Wait, then try again |
| Page | Code 404, or missing pictures | Check the address, reload |

## 4. One-page recap

**The story in eight lines**

1. Your phone joins the router by Wi-Fi and gets an IP address.
2. The router shares one outside address among all your devices, using ports.
3. DNS turns `example.com` into an address such as `203.0.113.80`.
4. Data is cut into packets. Routers pass each one along, a step at a time.
5. Between continents, packets travel as light through undersea cables.
6. TCP numbers the data and sends again whatever is lost.
7. TLS, the S in HTTPS, keeps it secret and unchanged, and checks the server’s name.
8. The server answers with a code and the page, and the browser draws it.

**Numbers worth knowing**

| What | Number |
|---|---|
| IPv4 addresses | about 4.3 billion |
| Usual largest packet | 1,500 bytes |
| Speed of light in fibre | about 200,000 km a second |
| Round trip over 8,000 km of cable | about 80 ms |
| Round trips before a new HTTPS page starts (TCP) | 3, plus DNS |

**Easy to mix up**

- **Wi-Fi and internet:** Wi-Fi is the radio link inside your home. The internet is everything beyond it.
- **Name and address:** `example.com` is for people. `203.0.113.80` is for machines.
- **IP and TCP:** IP tries to deliver each packet. TCP notices what is missing and repairs it.
- **Locked and honest:** HTTPS protects the conversation. It does not vouch for the person at the other end.

**Left out, for a next lesson:** how routers learn their directions, how phones use mobile data, and how the lock works inside.

## 5. Practice questions

**1.** Your phone shows full Wi-Fi, but no site opens on any device at home. Mobile data works. Where is the fault most likely?

- A. In the server of the site you want
- B. Between your router and your provider
- C. In your phone’s browser
- D. In the site’s certificate

**2.** A page is 4,000 bytes, and each packet can carry 1,460 bytes of it. How many packets are needed?

- A. 1
- B. 2
- C. 3
- D. 4

**3.** One packet of a page is lost halfway across an ocean. What happens over TCP?

- A. The page appears with a hole in it
- B. The router that lost it sends it again
- C. The whole page must be sent again from the start
- D. The server sends the missing data again

**4.** A site moves to a new address. You reach the new one, but a friend still reaches the old one for an hour. Why?

- A. Your friend’s resolver still has the old answer in its cache
- B. Your friend’s Wi-Fi is slower
- C. The undersea cable has not been updated
- D. Your friend’s phone uses a different port

**5.** A shop’s page uses HTTPS and opens with no warning. What do you know for certain?

- A. The people who run the shop are honest
- B. The shop’s server is close to your home
- C. The line is private and the name was checked
- D. The page will load every time you visit

### Answers

**1. B.** Every device at home fails while Wi-Fi is fine, so the fault lies just past the Wi-Fi: the router’s outside line or the provider.

- A: this would stop one site, not all of them.
- C: this would affect one phone, not every device.
- D: this would give a warning on one site.

**2. C.** Three packets can carry 3 × 1,460 = 4,380 bytes, so the third is partly empty.

- A: one packet carries 1,460 bytes, about a third of the page.
- B: two carry 2,920 bytes, which leaves 1,080 behind.
- D: one more than needed.

**3. D.** The server gets no confirmation for that data, so it sends it again.

- A: TCP hands data to the browser complete and in order.
- B: routers pass packets on; they do not keep copies to send later.
- C: only the missing part is repeated.

**4. A.** DNS answers are kept until their time limit runs out, and copies in different places run out at different times.

- B: slow Wi-Fi changes the speed, not the address.
- C: cables carry light and know nothing of names.
- D: a port keeps conversations apart; it does not choose the site.

**5. C.** That is what TLS checks and protects.

- A: a dishonest person can get a certificate for a name they own.
- B: HTTPS says nothing about distance.
- D: a locked line can still break, and a server can still fail.

## Sources

Read in December 2026. The explanations and figures here are our own.

- Addresses and packets: [RFC 791, Internet Protocol](https://www.rfc-editor.org/rfc/rfc791); [RFC 8200, IPv6](https://www.rfc-editor.org/rfc/rfc8200); [RFC 894, IP over Ethernet](https://www.rfc-editor.org/rfc/rfc894)
- Home networks: [RFC 1918, private addresses](https://www.rfc-editor.org/rfc/rfc1918); [RFC 2132, what a router can tell a new device](https://www.rfc-editor.org/rfc/rfc2132); [RFC 3022, sharing one address](https://www.rfc-editor.org/rfc/rfc3022)
- Names: [RFC 1034, Domain Names](https://www.rfc-editor.org/rfc/rfc1034); [RFC 9499, DNS words](https://www.rfc-editor.org/rfc/rfc9499); [IANA, root servers](https://www.iana.org/domains/root/servers); [MDN, What is a domain name?](https://developer.mozilla.org/en-US/docs/Learn_web_development/Howto/Web_mechanics/What_is_a_domain_name)
- Routes between networks: [RFC 4271, BGP](https://www.rfc-editor.org/rfc/rfc4271)
- Distance: [ITU, submarine cable resilience](https://www.itu.int/en/mediacentre/backgrounders/pages/submarine-cable-resilience.aspx); [TeleGeography, the 99% figure checked](https://resources.telegeography.com/2023-mythbusting-part-3); [TeleGeography, the speed of light in fibre](https://resources.telegeography.com/the-speed-of-light-never-changes-except-when-it-does)
- Delivery and locking: [RFC 9293, TCP](https://www.rfc-editor.org/rfc/rfc9293); [RFC 9846, TLS 1.3](https://www.rfc-editor.org/rfc/rfc9846); [RFC 9000, QUIC](https://www.rfc-editor.org/rfc/rfc9000); [MDN, TLS and certificates](https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Transport_Layer_Security)
- Web pages: [RFC 9110, HTTP](https://www.rfc-editor.org/rfc/rfc9110); [RFC 9114, HTTP/3](https://www.rfc-editor.org/rfc/rfc9114); [MDN, status codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status); [MDN, How browsers work](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/How_browsers_work)
- Teaching names and numbers: [IANA, example domains](https://www.iana.org/help/example-domains); [RFC 5737, addresses for documentation](https://www.rfc-editor.org/rfc/rfc5737)

## Terms from this section

| Term | Plain meaning |
|---|---|
| Browser | The app that asks for web pages and draws them. |
| Byte | A small unit of data, about one letter of plain English. |
| Cache | A stored copy kept close by, so that the next use is quicker. |
| Certificate | A digital identity card that shows a server really holds its name. |
| CSS | The language that says how a web page should look. |
| Data centre | A building that houses many servers, with steady power and fast connections. |
| DNS | The Domain Name System, which turns names into IP addresses. |
| Encryption | Scrambling data so that only the intended reader can read it. |
| HTML | The language that says what each part of a web page is. |
| HTTP | The rules for asking for a web page and answering. |
| HTTPS | HTTP carried inside a TLS lock. |
| Internet provider | The company that connects your home to the rest of the internet. |
| IP address | The number that says where a device can be reached. |
| JavaScript | The language that lets a web page react to you. |
| Key | The secret number needed to read encrypted data. |
| Millisecond | A thousandth of a second, written ms. |
| Network | Devices joined so that they can send each other data. |
| Packet | A small piece of data with the sender’s and receiver’s addresses on it. |
| Pixel | One of the tiny dots that make up a screen. |
| Port | A number that keeps separate conversations on one address apart. |
| Protocol | An agreed set of rules for talking. |
| Resolver | The helper that looks up a name in DNS for you. |
| Root server | A DNS server that knows who looks after each ending, such as .com. |
| Round trip | The time for a message to go there and an answer to come back. |
| Router | A box that passes packets from one network towards another. |
| Routing | Choosing the next step for each packet on its way to its address. |
| Server | A computer whose job is to wait for requests and answer them. |
| Status code | A number in the server’s answer that sums up the result. |
| TCP | The rules that number data and send lost parts again. |
| TLS | The rules that keep a connection secret and unchanged, and check who the server is. |
| Undersea cable | A cable on the sea floor that carries data between lands as light. |
| Wi-Fi | A way to send data by radio over a short distance. |
