/* jshint node: true */
'use strict';

// Check that all locales in www/app/locale provide the same messages as the
// English one, with the same placeholders, and that messageformat.js can
// compile them: translating a placeholder's name breaks the message, and so
// does a plural without an "other" form.

const fs = require('fs');
const path = require('path');

const dir = path.join(__dirname, 'www', 'app', 'locale');
const locales = {};

fs.readdirSync(dir).filter(name => name.endsWith('.js')).forEach(name => {
  const module = {
    config: fn => fn({locale: (id, obj) => { locales[id] = obj; }}),
    constant: () => module
  };
  const source = fs.readFileSync(path.join(dir, name), 'utf8');
  new Function('angular', source)({module: () => module});  // jshint ignore:line
});

// the names a plural or select form may have
const PLURAL = /^(zero|one|two|few|many|other|=\d+)$/;
const FORMS = {plural: PLURAL, selectordinal: PLURAL, select: /^[\w$][^\s,.+={}]*$/};

// Return the names of a message's placeholders, at any depth, or throw an
// Error for a message that messageformat.js rejects or never matches.
function placeholders(message) {
  const names = new Set();
  let pos = 0;

  function token(regexp, expected) {
    const match = regexp.exec(message.slice(pos));
    if (!match) {
      throw new Error(`expected ${expected} at position ${pos}`);
    }
    pos += match[0].length;
    return match[1];
  }

  // parse up to the end of the message, or of a plural or select form
  function parse(form) {
    while (pos < message.length && message[pos] !== '}') {
      if (message[pos] === '\\') {
        pos += 2;
      } else if (message[pos] !== '{') {
        ++pos;
      } else {
        names.add(token(/^\{\s*([^\s,.+={}#\\]+)\s*/, 'a name'));
        if (message[pos] === ',') {
          const type = token(/^,\s*(plural|selectordinal|select)\s*,\s*/, 'plural or select');
          const forms = [];
          token(/^(offset:\d+\s*)?/);
          while (pos < message.length && message[pos] !== '}') {
            forms.push(token(/^([^\s{}]+)\s*\{/, 'a form'));
            parse(true);
            token(/^(\})\s*/, '}');
          }
          if (!forms.includes('other')) {
            throw new Error(`${type} has no 'other' form`);
          }
          forms.filter(name => !FORMS[type].test(name)).forEach(name => {
            throw new Error(`${type} has unknown form '${name}'`);
          });
        }
        token(/^(\})/, '}');
      }
    }
    if (form !== (pos < message.length)) {
      throw new Error(form ? `missing } at position ${pos}` : `unexpected } at position ${pos}`);
    }
  }

  parse(false);
  return Array.from(names).sort().join(', ');
}

const reference = locales.en.messages;
const errors = [];

// a message's placeholders, or null for a message reported as an error
function check(id, key, message) {
  try {
    return placeholders(message);
  } catch (error) {
    errors.push(`${id}: '${key}': ${error.message}`);
    return null;
  }
}

const expected = {};
Object.keys(reference).forEach(key => {
  expected[key] = check('en', key, reference[key]);
});

Object.keys(locales).filter(id => id !== 'en').sort().forEach(id => {
  const messages = locales[id].messages;
  Object.keys(reference).filter(key => !(key in messages)).forEach(key => {
    errors.push(`${id}: missing message '${key}'`);
  });
  Object.keys(messages).forEach(key => {
    if (!(key in reference)) {
      errors.push(`${id}: unknown message '${key}'`);
      return;
    }
    const actual = check(id, key, messages[key]);
    if (actual !== null && expected[key] !== null && actual !== expected[key]) {
      errors.push(`${id}: '${key}' uses {${actual}} instead of {${expected[key]}}`);
    }
  });
});

errors.forEach(error => console.error(error));
process.exit(errors.length ? 1 : 0);
