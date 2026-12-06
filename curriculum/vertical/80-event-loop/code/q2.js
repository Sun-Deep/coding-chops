async function load() {
  console.log("1");
  await null;
  console.log("2");
}
setTimeout(() => console.log("3"), 0);
load();
console.log("4");
